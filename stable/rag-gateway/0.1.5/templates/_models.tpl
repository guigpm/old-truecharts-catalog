{{- define "rag.gateway.legacyModels" -}}
{{- $settings := .Values.settings -}}
{{- $legacy := dict "mattioli-infra" (dict "model" "qwen3:8b") "mattioli-dev" (dict "model" "qwen2.5-coder:7b") -}}
{{- if and $settings.secondary (ne $settings.secondaryMode "disabled") -}}
  {{- $_ := set $legacy $settings.secondaryAlias (dict "model" $settings.secondaryModel "url" $settings.secondary
        "context" (int $settings.secondaryContext) "output" (int $settings.secondaryOutput)) -}}
{{- end -}}
{{- with $settings.models -}}
  {{- $legacy = fromJson . -}}
  {{- if or (empty $legacy) (hasKey $legacy "Error") -}}
    {{- fail "Legacy model aliases must be a nonempty JSON object" -}}
  {{- end -}}
{{- end -}}
{{- $legacy | toJson -}}
{{- end -}}

{{- define "rag.gateway.models" -}}
{{- $settings := .Values.settings -}}
{{- $legacy := include "rag.gateway.legacyModels" . | fromJson -}}
{{- $assistant := dict "model" "qwen3:8b" -}}
{{- $models := dict
      "mattioli-assistant" $assistant
      "mattioli-reasoning" (dict "model" "gpt-oss:20b" "context" (int $settings.secondaryContext))
-}}
{{- range $alias, $route := $legacy -}}
  {{- $_ := set $models $alias $route -}}
{{- end -}}
{{- if not (hasKey $models "mattioli-dev") -}}
  {{- $_ := set $models "mattioli-dev" (dict "model" "qwen2.5-coder:7b") -}}
{{- end -}}
{{- if $settings.routes -}}
  {{- $models = dict -}}
  {{- range $settings.routes -}}
    {{- $alias := trim (default "" .alias) -}}
    {{- $model := trim (default "" .model) -}}
    {{- if or (not (regexMatch "^[a-zA-Z0-9][a-zA-Z0-9._-]*$" $alias)) (not $model) -}}
      {{- fail "Each model route needs a valid alias and Ollama model name" -}}
    {{- end -}}
    {{- if hasKey $models $alias -}}
      {{- fail (printf "Duplicate model alias: %s" $alias) -}}
    {{- end -}}
    {{- $defaultContext := ternary $settings.secondaryContext $settings.context (regexMatch "^gpt-oss(:|$)" $model) -}}
    {{- $context := int (default $defaultContext .context) -}}
    {{- $output := int (default $.Values.settings.maxOutput .output) -}}
    {{- if or (lt $context 512) (lt $output 1) (ge $output $context) -}}
      {{- fail (printf "Invalid context or output limit for model alias %s" $alias) -}}
    {{- end -}}
    {{- $route := dict "model" $model "context" $context "output" $output -}}
    {{- with trim (default "" .endpoint) -}}
      {{- if not (regexMatch "^https?://[^[:space:]/?#@]+(/[^[:space:]?#]*)?$" .) -}}
        {{- fail (printf "Invalid Ollama endpoint for model alias %s" $alias) -}}
      {{- end -}}
      {{- $_ := set $route "url" . -}}
    {{- end -}}
    {{- $_ := set $models $alias $route -}}
  {{- end -}}
{{- end -}}
{{- if not (hasKey $models "mattioli-infra") -}}
  {{- $_ := set $models "mattioli-infra" (default $assistant (get $models "mattioli-assistant")) -}}
{{- end -}}
{{- $models | toJson -}}
{{- end -}}
