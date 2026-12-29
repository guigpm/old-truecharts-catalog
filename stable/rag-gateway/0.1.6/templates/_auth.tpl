{{- define "rag.auth.owned" -}}
{{- if and .secret
  (eq (dig "metadata" "annotations" "meta.helm.sh/release-name" "" .secret) .root.Release.Name)
  (eq (dig "metadata" "annotations" "meta.helm.sh/release-namespace" "" .secret) .root.Release.Namespace)
  (eq (dig "metadata" "annotations" "rag.catalog/managed-credentials" "" .secret) "true") -}}
true
{{- end -}}
{{- end -}}

{{- define "rag.auth.mode" -}}
{{- $mode := .Values.credentials.mode -}}
{{- if not (has $mode (list "managed" "existing")) -}}
  {{- fail "Select managed or existing credential management" -}}
{{- end -}}
{{- if and (eq $mode "managed") .Release.IsUpgrade (not (or .Values.credentials.qdrantKey .Values.credentials.gatewayKey .Values.credentials.scopes .Values.credentials.aliases .Values.credentials.additional .Values.credentials.revokeAdditional .Values.credentials.secondaryKey)) -}}
  {{- $secret := lookup "v1" "Secret" .Release.Namespace "rag-gateway-auth" -}}
  {{- $deployment := lookup "apps/v1" "Deployment" .Release.Namespace .Release.Name -}}
  {{- if and (ne (include "rag.auth.owned" (dict "root" . "secret" $secret)) "true")
    (ne (dig "metadata" "annotations" "rag.catalog/credential-mode" "" $deployment) "managed") -}}
    {{- $mode = "existing" -}}
  {{- end -}}
{{- end -}}
{{- $mode -}}
{{- end -}}

{{- define "rag.auth.name" -}}
{{- if eq (include "rag.auth.mode" .) "managed" -}}
rag-gateway-auth
{{- else -}}
  {{- required "An existing application Secret name is required"
      (default .Values.endpoints.authSecret .Values.credentials.existingSecret) -}}
{{- end -}}
{{- end -}}

{{- define "rag.auth.grant" -}}
{{- $scopes := uniq .scopes -}}
{{- $aliases := uniq .aliases -}}
{{- if or (empty $scopes) (empty $aliases) -}}
  {{- fail "Authorized scopes and model aliases are required in managed mode" -}}
{{- end -}}
{{- range $scopes -}}
  {{- if not (has . (list "knowledge" "repositories" "animes")) -}}
    {{- fail "Authorized scopes must be knowledge, repositories or animes" -}}
  {{- end -}}
{{- end -}}
{{- range $aliases -}}
  {{- if or (empty .) (not (hasKey $.models .)) -}}
    {{- fail "Authorized model aliases must match configured Gateway aliases" -}}
  {{- end -}}
{{- end -}}
{{- dict "scopes" $scopes "models" $aliases | toJson -}}
{{- end -}}
