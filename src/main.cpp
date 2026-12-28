#include "facedetectcnn.h"
#include <algorithm>
#include <climits>
#include <memory>
#include <mutex>
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <string>
#include <tuple>
#include <vector>
namespace py = pybind11;

using Face = std::tuple<int, int, int, int, int>;

// Shared by RGB and BGR within this backend. YuNet lazily writes global
// filters on its first call; subsequent calls only read them.
static std::once_flag initialized;

static std::vector<Face> detect(int width, int height, py::bytes pixels, bool rgb) {
  // YuNet stores coordinates as signed shorts and uses int byte offsets
  // for intermediate feature maps (up to 128 bytes per half-size pixel).
  if (width <= 0 || height <= 0 || width > SHRT_MAX || height > SHRT_MAX ||
      ((width + 31) / 32) * ((height + 31) / 32) > INT_MAX / (16 * 16 * 128))
    throw py::value_error("invalid or unsupported image dimensions");
  const size_t size = size_t(width) * height * 3;
  if (size_t(PyBytes_Size(pixels.ptr())) != size)
    throw py::value_error("expected exactly width * height * 3 bytes");
  const auto *src = reinterpret_cast<const unsigned char *>(PyBytes_AsString(pixels.ptr()));
  py::gil_scoped_release release;
  auto image = std::make_unique<unsigned char[]>(size);
  if (rgb) {
    for (size_t i = 0; i < size; i += 3) {
      image[i] = src[i + 2];
      image[i + 1] = src[i + 1];
      image[i + 2] = src[i];
    }
  } else {
    std::copy_n(src, size, image.get());
  }
  alignas(int) unsigned char buffer[FACEDETECTION_RESULT_BUFFER_SIZE];
  int *results = nullptr;
  auto infer = [&] {
    results = facedetect_cnn(buffer, image.get(), width, height, width * 3);
    if (!results) throw std::runtime_error("YuNet inference failed");
  };
  std::call_once(initialized, infer);
  if (!results) infer();
  std::vector<Face> output;
  for (int i = 0; i < results[0]; ++i) {
    const auto *p = reinterpret_cast<const short *>(results + 1) +
                    FACEDETECTION_RESULT_STRIDE_SHORTS * i;
    output.emplace_back(p[1], p[2], p[3], p[4], p[0]);
  }
  return output;
}

#if !defined(_ENABLE_AVX2) && !defined(_ENABLE_AVX512) && !defined(_ENABLE_NEON)
#define MDC_BASELINE
#if defined(_M_X64)
#include <intrin.h>
#elif defined(__linux__) && defined(__aarch64__)
#include <sys/auxv.h>
#include <asm/hwcap.h>
#endif

// Run only in the baseline module, before importing any optimized code.
static std::vector<std::string> cpu_backends() {
  std::vector<std::string> result;
#if defined(_M_X64)
  int regs[4];
  __cpuid(regs, 0);
  if (regs[0] < 7) return result;
  __cpuidex(regs, 1, 0);
  constexpr int required = (1 << 27) | (1 << 28) | (1 << 12); // OSXSAVE, AVX, FMA
  if ((regs[2] & required) != required) return result;
  const auto state = _xgetbv(0);
  __cpuidex(regs, 7, 0);
  const unsigned features = regs[1];
  constexpr unsigned avx2 = (1u << 5) | (1u << 3) | (1u << 8); // AVX2, BMI1/2
  if ((state & 6) != 6 || (features & avx2) != avx2) return result;
  // MSVC /arch:AVX512 can use F, DQ, CD, BW and VL, plus OS ZMM/opmask state.
  constexpr unsigned avx512 = 0xd0030000u;
  if ((state & 0xe6) == 0xe6 && (features & avx512) == avx512)
    result.emplace_back("avx512");
  result.emplace_back("avx2");
#elif defined(__x86_64__) && (defined(__GNUC__) || defined(__clang__))
  if (__builtin_cpu_supports("avx2") && __builtin_cpu_supports("fma")) {
    if (__builtin_cpu_supports("avx512f")) result.emplace_back("avx512");
    result.emplace_back("avx2");
  }
#elif defined(__linux__) && defined(__aarch64__)
  if (getauxval(AT_HWCAP) & HWCAP_ASIMD) result.emplace_back("neon");
#elif defined(_M_ARM64) || (defined(__APPLE__) && defined(__aarch64__))
  result.emplace_back("neon");
#endif
  return result;
}
#endif

PYBIND11_MODULE(MDC_MODULE, m) {
#ifdef MDC_BASELINE
  m.def("cpu_backends", &cpu_backends);
#endif
  m.doc() = "YuNet face detection for packed pixels";
  m.def("detectRGB", [](int w, int h, py::bytes img) { return detect(w, h, img, true); });
  m.def("detectBGR", [](int w, int h, py::bytes img) { return detect(w, h, img, false); });
}
