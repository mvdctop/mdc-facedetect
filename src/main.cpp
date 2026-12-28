#include "facedetectcnn.h"
#include <cstdio>
#include <cstring>
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include <string>
#include <vector>
namespace py = pybind11;

#define DETECT_BUFFER_SIZE 0x9000

std::vector<std::tuple<int, int, int, int, int>>
detectRGB(int width, int height, const char *input_ptr) {
  unsigned char *pBuffer = (unsigned char *)malloc(DETECT_BUFFER_SIZE);
  if (!pBuffer) {
    throw std::runtime_error("Can not alloc detect buffer.");
  }

  int imageBufferSize = width * height * 3;
  unsigned char *imageBuffer =
      (unsigned char *)malloc(imageBufferSize * sizeof(unsigned char));
  if (!pBuffer) {
    throw std::runtime_error("Can not alloc image buffer.");
  }
  memcpy(imageBuffer, input_ptr, imageBufferSize * sizeof(unsigned char));
  for (int idx = 0; idx < imageBufferSize; idx += 3) {
    unsigned char r = imageBuffer[idx];
    unsigned char b = imageBuffer[idx + 2];
    imageBuffer[idx] = b;
    imageBuffer[idx + 2] = r;
  }

  int *pResults = nullptr;
  pResults = facedetect_cnn(pBuffer, imageBuffer, width, height, width * 3);

  std::vector<std::tuple<int, int, int, int, int>> output;
  int num_result = pResults ? pResults[0] : 0;
  for (int i = 0; i < num_result; ++i) {
    short *p = ((short *)(pResults + 1)) + 16 * i;
    int confidence = p[0];
    int x = p[1];
    int y = p[2];
    int w = p[3];
    int h = p[4];
    output.push_back(std::make_tuple(x, y, w, h, confidence));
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
  m.doc() =
      "A tiny and fast face detector with no numpy dependency"; // optional
                                                                // module
                                                                // docstring
  m.def("detectRGB", &detectRGB, "detection function requires RGB bytes");
}
