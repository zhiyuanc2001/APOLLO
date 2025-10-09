BASE_PATH="your model dir"

export CUDA_VISIBLE_DEVICES=0
export VLLM_LOGGING_LEVEL=WARNING

vllm serve ${BASE_PATH}/Qwen/Qwen3-8B \
    --served-model-name Qwen3-8B \
    --enable-auto-tool-choice \
    --tool-call-parser hermes \
    --reasoning-parser deepseek_r1 \
    --gpu-memory-utilization 0.9 \
    --tensor-parallel-size 1 \
    --port 8000