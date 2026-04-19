#!/bin/bash
HOST="$1"
OUT="./audit-data/protocol.json"
PING=$(ping -c 4 -W 2 "$HOST" 2>/dev/null | tail -1 | awk -F'/' '{print $5}')
# curl timing
TLS_TIMES=$(curl -sS -o /dev/null -w '{"namelookup":%{time_namelookup},"connect":%{time_connect},"appconnect":%{time_appconnect},"starttransfer":%{time_starttransfer},"total":%{time_total},"http_version":"%{http_version}"}' "https://$HOST/" 2>/dev/null)
# Alt-Svc
ALT_SVC=$(curl -sSI --max-time 15 "https://$HOST/" 2>/dev/null | awk -F': ' 'tolower($1)=="alt-svc" {print $2}' | tr -d '\r\n')
# IPv6
IPV6_OK=$(curl -sS -6 --max-time 8 -o /dev/null -w "%{http_code}" "https://$HOST/" 2>/dev/null || echo "0")
# TLS version + cipher
TLS_INFO=$(echo | openssl s_client -connect "$HOST:443" -servername "$HOST" -tls1_3 2>/dev/null | grep -E "Protocol|Cipher" | head -2 | tr '\n' ';')
# ECH support
ECH=$(dig +short HTTPS "$HOST" 2>/dev/null | grep -Eo 'ech=[^ ]+' | head -1 || echo "")
# 0-RTT early data probe
EARLY_DATA=$(echo | openssl s_client -connect "$HOST:443" -servername "$HOST" -tls1_3 -sess_out /tmp/_sess.pem 2>/dev/null | grep -i "Early data" | head -1 || echo "none")
python3 <<PY
import json
print(json.dumps({
  "host": "$HOST",
  "rtt_ms_avg": "$PING",
  "curl_timing": $TLS_TIMES if """$TLS_TIMES""".strip() else {},
  "alt_svc": """$ALT_SVC""".strip() or None,
  "http3_advertised": "h3" in """$ALT_SVC""".lower(),
  "ipv6_reachable": "$IPV6_OK" == "200",
  "tls_info": """$TLS_INFO""".strip(),
  "ech_https_rr": """$ECH""".strip() or None,
  "early_data_status": """$EARLY_DATA""".strip(),
}, indent=2))
PY
