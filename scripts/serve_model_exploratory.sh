#!/bin/zsh
# Exploratory second-model server for the multi-LLM comparison.
# Does not replace the frozen Qwen2.5-7B participant (scripts/serve_model.sh).
# Thinking/reasoning stays off so letter-only stays letter-only.

llama-server \
  -hf Qwen/Qwen3-14B-GGUF:Q4_K_M \
  -c 2048 \
  -ngl 99 \
  -np 1 \
  --slot-prompt-similarity 0 \
  --host 127.0.0.1 \
  --port 8088 \
  --temp 0 \
  --seed 2036 \
  --reasoning off
