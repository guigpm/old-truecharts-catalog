{{- define "qdrant.legacyService" -}}
{{- if and (eq .Values.service.type "auto") .Release.IsUpgrade -}}
  {{- $service := lookup "v1" "Service" .Release.Namespace .Release.Name -}}
  {{- if or (not $service) (eq (dig "spec" "type" "" $service) "LoadBalancer") -}}true{{- end -}}
{{- end -}}
{{- end -}}

{{- define "qdrant.volume" -}}
{{- $path := index .root.Values.storage (printf "%sHostPath" .name) -}}
{{- $type := index .root.Values.storage (printf "%sType" .name) -}}
{{- if eq $type "hostPath" -}}
  {{- if or (not (regexMatch "^/mnt/[^/]+/[^/]+" $path)) (regexMatch "(^|/)[.][.]?(/|$)" $path) -}}
    {{- fail (printf "Qdrant %s HostPath must be an existing dataset below /mnt/<pool>/" .name) -}}
  {{- end }}
hostPath:
  path: {{ $path | quote }}
  type: Directory
{{- else if eq $type "pvc" -}}
persistentVolumeClaim:
  claimName: {{ .root.Release.Name }}-{{ .name }}
{{- else -}}
  {{- fail (printf "Invalid Qdrant storage type %q" $type) -}}
{{- end -}}
{{- end -}}

{{- define "qdrant.selector" -}}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/name: qdrant
{{- end -}}
