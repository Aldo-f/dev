{{- define "urbanfix.fullname" -}}
{{ .Chart.Name }}
{{- end }}

{{- define "urbanfix.labels" -}}
app.kubernetes.io/name: {{ .Chart.Name }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
app.kubernetes.io/part-of: home-lab
{{- end }}
