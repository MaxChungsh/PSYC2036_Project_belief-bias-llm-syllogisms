#!/bin/zsh
# Stop the local participant server(s). Safe to run if already off.
pkill -f "llama-server -hf Qwen/Qwen2.5-7B-Instruct-GGUF" 2>/dev/null || true
pkill -f "llama-server -hf Qwen/Qwen3-14B-GGUF" 2>/dev/null || true
pkill -f "llama-server -hf bartowski/Meta-Llama-3.1-8B-Instruct-GGUF" 2>/dev/null || true
still=0
for pat in \
  "llama-server -hf Qwen/Qwen2.5-7B-Instruct-GGUF" \
  "llama-server -hf Qwen/Qwen3-14B-GGUF" \
  "llama-server -hf bartowski/Meta-Llama-3.1-8B-Instruct-GGUF"; do
  if pgrep -f "$pat" >/dev/null; then
    still=1
  fi
done
if [[ "$still" -eq 1 ]]; then
  echo "server still running"
  exit 1
fi
echo "server off"
