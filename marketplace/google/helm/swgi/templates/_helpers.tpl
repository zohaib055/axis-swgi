{{- define "swgi.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "swgi.fullname" -}}
{{- if .Values.fullnameOverride -}}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- $name := default .Chart.Name .Values.nameOverride -}}
{{- if contains $name .Release.Name -}}
{{- .Release.Name | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}
{{- end -}}

{{- define "swgi.serviceAccountName" -}}
{{- printf "%s-operator" (include "swgi.fullname" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "swgi.namespace" -}}
{{- default .Release.Namespace .Values.namespaceOverride -}}
{{- end -}}
