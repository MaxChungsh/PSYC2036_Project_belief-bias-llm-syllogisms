#!/bin/zsh
# Exploratory cross-family second model for multi-LLM comparison.
# Does not replace the frozen Qwen2.5-7B participant (scripts/serve_model.sh).

llama-server \
  -hf bartowski/Meta-Llama-3.1-8B-Instruct-GGUF:Q4_K_M \
  -c 2048 \
  -ngl 99 \
  -np 1 \
  --slot-prompt-similarity 0 \
  --host 127.0.0.1 \
  --port 8088 \
  --temp 0 \
  --seed 2036 \
  --reasoning off
