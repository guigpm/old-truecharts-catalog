{{- define "anime.storage.hostPaths" -}}
{{- $paths := dict "library" (required "Select the organized library dataset" .Values.storage.library) -}}
{{- if empty .Values.storage.sources -}}{{- fail "Select one or more read-only source datasets" -}}{{- end -}}
{{- range .Values.storage.sources -}}
  {{- if not (regexMatch "^[a-z0-9]([a-z0-9-]{0,30}[a-z0-9])?$" .name) -}}
    {{- fail "Use a unique lowercase source identifier" -}}
  {{- end -}}
  {{- $key := printf "source-%s" .name -}}
  {{- if hasKey $paths $key -}}{{- fail "Duplicate source identifier" -}}{{- end -}}
  {{- $_ := set $paths $key (required "Select a dataset for each source" .path) -}}
{{- end -}}
{{- range $key := list "data" "temporary" "knowledge" -}}
  {{- $path := get $.Values.storage $key | default "" | trim -}}
  {{- $canonical := clean $path -}}
  {{- $selectorRoot := or (eq $canonical "/mnt") (regexMatch "^/mnt/[^/]+$" $canonical) -}}
  {{- if and $path (not $selectorRoot) -}}
    {{- $_ := set $paths $key $path -}}
  {{- end -}}
{{- end -}}
{{- $cacheMode := .Values.storage.cacheMode | default "temporary" -}}
{{- if eq $cacheMode "dataset" -}}
  {{- $cache := .Values.storage.cache | default "" | trim -}}
  {{- if or (not (regexMatch "^/mnt/[^/]+/[^/]+(/[^/]+)*$" $cache)) (ne (clean $cache) $cache) -}}
    {{- fail "Cache storage is Existing dataset. Select a directory inside a pool or switch to Temporary volume." -}}
  {{- end -}}
  {{- $_ := set $paths "cache" $cache -}}
{{- else if ne $cacheMode "temporary" -}}
  {{- fail "Invalid Cache storage mode" -}}
{{- end -}}
{{- range $key, $path := $paths -}}
  {{- if or (not (regexMatch "^/mnt/[^/]+/[^/]+(/[^/]+)*$" $path)) (ne (clean $path) $path) -}}
    {{- fail (printf "Select a canonical dataset path for %s below /mnt/<pool>/" $key) -}}
  {{- end -}}
  {{- range $other, $remote := $paths -}}
    {{- if and (ne $key $other) (or (eq $path $remote) (hasPrefix (printf "%s/" $path) $remote)) -}}
      {{- fail (printf "Storage paths %s and %s must not overlap" $key $other) -}}
    {{- end -}}
  {{- end -}}
{{- end -}}
{{- $paths | toJson -}}
{{- end -}}
