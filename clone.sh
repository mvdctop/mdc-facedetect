#!/bin/sh
set -eu

cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

revision=6e55db2de7f008c093048cc69384d98780a60cb4
git init -q "$tmp/YuNet"
git -C "$tmp/YuNet" fetch --depth 1 https://github.com/ShiqiYu/YuNet "$revision"
git -C "$tmp/YuNet" checkout -q --detach FETCH_HEAD
mkdir -p vendor/yunet
cp -R "$tmp/YuNet/src/." vendor/yunet/
# Keep the additional libfacedetection copyright notice when syncing YuNet.
sed '/^Copyright (c) 2015-2019, Shiqi Yu/a\
Copyright (c) 2023-2025, Shiqi Yu, all rights reserved.
' "$tmp/YuNet/LICENSE" > vendor/yunet/LICENSE
git -C "$tmp/YuNet" log -1 --format='Synced YuNet %H'
