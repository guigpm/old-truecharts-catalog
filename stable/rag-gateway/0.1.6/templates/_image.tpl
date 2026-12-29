{{- define "rag.image.reference" -}}
{{- $source := default "chart" .Values.image.source -}}
{{- if eq $source "chart" -}}
  {{- required "The chart is missing its verified image reference" (.Files.Get "files/image.txt" | trim) -}}
{{- else if eq $source "custom" -}}
  {{- required "Provide a custom image reference when Image source is Custom" (.Values.image.customRef | trim) -}}
{{- else -}}
  {{- fail "Invalid image source" -}}
{{- end -}}
{{- end -}}
