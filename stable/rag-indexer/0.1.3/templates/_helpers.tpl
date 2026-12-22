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
