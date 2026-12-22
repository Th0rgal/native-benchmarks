// Included by the CUDA programs before io.h. Device buffers are allocated once per
// process, untimed. run() is host memory to host memory; extra_ns is the kernels alone.
#pragma once
#define HAVE_INIT
#include <cuda_runtime.h>
#include "common.h"
#define CK(e) do { cudaError_t r_ = (e); if (r_ != cudaSuccess) { fprintf(stderr, "%s:%d: %s\n", __FILE__, __LINE__, cudaGetErrorString(r_)); exit(4); } } while (0)
template <class T> static T *dev(u64 count) { T *p; CK(cudaMalloc(&p, (count ? count : 1) * sizeof(T))); return p; }
static void to_dev(void *d, const void *h, u64 bytes) { CK(cudaMemcpy(d, h, bytes, cudaMemcpyHostToDevice)); }
static void to_host(void *h, const void *d, u64 bytes) { CK(cudaMemcpy(h, d, bytes, cudaMemcpyDeviceToHost)); }
// time a sequence of launches, including the final wait
template <class F> static void kernels(F f) { CK(cudaDeviceSynchronize()); u64 t = now_ns(); f(); CK(cudaDeviceSynchronize()); extra_ns += now_ns() - t; }
