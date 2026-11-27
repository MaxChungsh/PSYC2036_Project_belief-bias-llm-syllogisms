#!/bin/zsh
# Local instruct model for the belief-bias protocol.
# Thinking is off so the letter-only condition stays letter-only.
# Weights cache outside this folder on first run.

llama-server \
  -hf Qwen/Qwen2.5-7B-Instruct-GGUF:Q4_K_M \
  -c 2048 \
  -ngl 99 \
  -np 1 \
  --slot-prompt-similarity 0 \
  --host 127.0.0.1 \
  --port 8088 \
  --temp 0 \
  --seed 2036 \
  --reasoning off
