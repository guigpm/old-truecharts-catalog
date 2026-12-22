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

{{- define "qdrant.auth" -}}
{{- $settings := .Values.qdrant -}}
{{- $name := printf "%s-auth" .Release.Name -}}
{{- $current := lookup "v1" "Secret" .Release.Namespace $name -}}
{{- $owned := and $current
  (eq (dig "metadata" "annotations" "meta.helm.sh/release-name" "" $current) .Release.Name)
  (eq (dig "metadata" "annotations" "meta.helm.sh/release-namespace" "" $current) .Release.Namespace) -}}
{{- $credentials := dict -}}
{{- range $field, $keys := dict "apiKey" (list "api-key" "QDRANT_API_KEY") "readOnlyApiKey" (list "read-only-api-key" "QDRANT_READ_ONLY_API_KEY") -}}
  {{- $mode := index $settings (printf "%sMode" $field) -}}
  {{- $external := index $settings (printf "%sSecret" $field) -}}
  {{- $value := index $settings $field -}}
  {{- if not (has $mode (list "managed" "existing")) -}}
    {{- fail "Invalid Qdrant credential mode" -}}
  {{- end -}}
  {{- if or (eq $mode "existing") (and $external (not $value)) -}}
    {{- if and $owned (eq $external $name) -}}
      {{- fail "Select a different external Secret name when leaving Qdrant managed mode" -}}
    {{- end -}}
    {{- $_ := set $credentials $field (dict "name" (required "An existing Qdrant Secret name is required" $external) "key" (last $keys)) -}}
  {{- else -}}
    {{- if $external -}}
      {{- fail "Choose a direct value or an existing Secret for the Qdrant key" -}}
    {{- end -}}
    {{- if $owned -}}
      {{- $value = default (dig "data" (first $keys) "" $current | b64dec) $value -}}
    {{- end -}}
    {{- if $value -}}
      {{- if and $current (not $owned) -}}
        {{- fail "The managed Qdrant Secret name is already in use" -}}
      {{- end -}}
      {{- $_ := set $credentials $field (dict "name" $name "key" (first $keys) "value" $value) -}}
    {{- end -}}
  {{- end -}}
{{- end -}}
{{- if and (dig "apiKey" "value" "" $credentials)
  (eq (dig "apiKey" "value" "" $credentials) (dig "readOnlyApiKey" "value" "" $credentials)) -}}
  {{- fail "Qdrant read-only API key must differ from the API key" -}}
{{- end -}}
{{- $credentials | toJson -}}
{{- end -}}
