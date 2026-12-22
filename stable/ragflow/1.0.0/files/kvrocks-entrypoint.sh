#!/bin/sh
set -eu

# Kvrocks has no environment expansion in its configuration.
: "${REDIS_PASSWORD:?Missing Kvrocks password}"
umask 077
config=$(mktemp /tmp/ragflow-kvrocks.XXXXXX)
{
  printf '%s\n' 'bind 0.0.0.0' 'port 6379' 'dir /var/lib/kvrocks'
  printf 'requirepass %s\n' "$REDIS_PASSWORD"
} > "$config"
exec kvrocks -c "$config" --dir /var/lib/kvrocks
