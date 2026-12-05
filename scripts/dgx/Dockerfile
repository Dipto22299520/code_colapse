# Thin layer over NVIDIA's vLLM container (built for GB10 / ARM64). It adds the pipeline's
# CPU-side Python packages and pins numpy at the version the container ships, so its
# torch / vLLM stay as NVIDIA built them.
ARG BASE
FROM ${BASE}
RUN python3 -m pip install --no-cache-dir \
        "numpy==$(python3 -c 'import numpy; print(numpy.__version__)')" pandas matplotlib pyyaml tqdm pytest \
 && (python3 -c "import accelerate" 2>/dev/null || python3 -m pip install --no-cache-dir --no-deps accelerate) \
 && python3 -c "import numpy, pandas, matplotlib, yaml, tqdm, pytest, torch; print('torch', torch.__version__, 'numpy', numpy.__version__)"
