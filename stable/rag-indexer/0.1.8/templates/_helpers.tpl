{{- define "rag.volume" -}}
{{- if .path -}}
{{- if or (not (regexMatch "^/mnt/[^/]+/[^/]+" .path)) (regexMatch "(^|/)[.][.]?(/|$)" .path) }}
{{- fail (printf "%s must point to a directory inside a pool, for example /mnt/SSD/NAS-AI/repositories. For optional repositories, you can set Repositories source to Disabled." .field) }}
{{- end }}
hostPath:
  path: {{ .path | quote }}
  type: Directory
{{- else }}
persistentVolumeClaim:
  claimName: {{ .claim | quote }}
{{- end }}
{{- end }}

{{- define "rag.selectedPath" -}}
{{- $path := . | default "" | trim -}}
{{- if not (has $path (list "/mnt" "/mnt/")) -}}
{{- $path -}}
{{- end -}}
{{- end -}}

{{- define "rag.identity" -}}
{{- if or (lt (int64 .) 1) (gt (int64 .) 2147483647) -}}
{{- fail "Indexer UID and GID must be non-root IDs between 1 and 2147483647" -}}
{{- end -}}
{{- int64 . -}}
{{- end -}}
