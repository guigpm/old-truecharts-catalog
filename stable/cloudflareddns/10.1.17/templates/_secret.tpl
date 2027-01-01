{{/* Define the secret */}}
{{- define "cloudflareddns.secret" -}}
{{- $cfddns := .Values.cloudflareddns -}}
{{- $container := .Values.workload.main.podSpec.containers.main -}}
{{- $manualEnv := deepCopy ($container.env | default dict) -}}
{{- range $container.envList -}}
  {{- $_ := set $manualEnv .name true -}}
{{- end -}}
{{- $domains := list }}
{{- $records := list }}
{{- $zones := list }}
{{- range $item := $cfddns.host_zone_record }}
  {{- $domains = mustAppend $domains $item.domain }}
  {{- $records = mustAppend $records $item.record }}
  {{- $zones = mustAppend $zones $item.zone }}
{{- end }}
enabled: true
data:
  {{- with $cfddns.user }}
  CF_USER: {{ . | quote }}
  {{- end }}
  {{- with $cfddns.api_key }}
  CF_APIKEY: {{ . | quote }}
  {{- end }}
  {{- with $cfddns.api_token }}
  CF_APITOKEN: {{ . | quote }}
  {{- end }}
  {{- with $cfddns.api_token_zone }}
  CF_APITOKEN_ZONE: {{ . | quote }}
  {{- end }}
  {{- if not (hasKey $manualEnv "UPDATE_IPV4") }}
  UPDATE_IPV4: {{ $cfddns.update_ipv4 | quote }}
  {{- end }}
  {{- if not (hasKey $manualEnv "UPDATE_IPV6") }}
  UPDATE_IPV6: {{ $cfddns.update_ipv6 | quote }}
  {{- end }}
  INTERVAL: {{ $cfddns.interval | quote }}
  LOG_LEVEL: {{ $cfddns.log_level | quote }}
  DETECTION_MODE: {{ $cfddns.detect_override | default $cfddns.detect_mode | quote }}
  CF_ZONES: {{ join ";" $zones | quote }}
  CF_HOSTS: {{ join ";" $domains | quote }}
  CF_RECORDTYPES: {{ join ";" $records | quote }}
{{- end -}}
