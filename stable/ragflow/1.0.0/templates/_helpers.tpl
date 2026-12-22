{{- define "ragflow.path" -}}
{{- $path := . | default "" | trim -}}
{{- if not (has $path (list "" "/mnt" "/mnt/")) -}}
  {{- if or (not (regexMatch "^/mnt/[^/]+/[^/]+" $path)) (regexMatch "(^|/)[.][.]?(/|$)" $path) -}}
    {{- fail "Select an existing dataset below /mnt/<pool>/" -}}
  {{- end -}}
  {{- clean $path -}}
{{- end -}}
{{- end -}}

{{- define "ragflow.volume" -}}
{{- $path := include "ragflow.path" .path -}}
{{- if $path }}
hostPath:
  path: {{ $path | quote }}
  type: Directory
{{- else }}
persistentVolumeClaim:
  claimName: {{ .claim }}
{{- end -}}
{{- end -}}
