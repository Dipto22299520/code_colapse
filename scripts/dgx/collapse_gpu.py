"""`collapse` for the GPU steps on a DGX Spark: the same CLI, with vLLM's memory share taken
from GPU_UTIL (default 0.5) instead of the package's fixed 0.88.

GB10 memory is unified (CPU and GPU share 128 GB), so 0.88 would leave the CPU side about
15 GB. A 1.5B model needs ~3 GB of weights plus at most ~30 GB of KV cache (256 sequences x
4096 tokens x 28 KB), which fits in half. The package code is unchanged; only this one
keyword is overridden, and it does not change what is sampled.

  python3 scripts/dgx/collapse_gpu.py sample --suite sban --model qwen --ckpt base
"""
import os
import sys

import vllm

UTIL = float(os.environ.get("GPU_UTIL", "0.5"))
_init = vllm.LLM.__init__


def _with_util(self, *args, **kwargs):
    kwargs["gpu_memory_utilization"] = UTIL
    _init(self, *args, **kwargs)


vllm.LLM.__init__ = _with_util

if __name__ == "__main__":  # vLLM worker processes may re-import this file
    from collapse import cli

    print(f"vLLM {vllm.__version__}, gpu_memory_utilization={UTIL}", flush=True)
    cli.main(sys.argv[1:])
