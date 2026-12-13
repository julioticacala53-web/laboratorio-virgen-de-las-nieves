# Funciones para probar la API por el Gateway (http://localhost:8080) con sesión y CSRF, como el navegador.
GW=http://localhost:8080
D=/tmp/claude-1000/s/857359346807/scratchpad/sesiones
mkdir -p "$D"
xsrf() { awk '$6=="XSRF-TOKEN"{print $7}' "$D/$1.txt" | tail -1; }
pedir() {   # pedir <sesion> <METODO> <ruta> [json]
  local s=$1 m=$2 r=$3 j=$4
  [ -f "$D/$s.txt" ] || curl -s -c "$D/$s.txt" -o /dev/null "$GW/api/auth/me"
  if [ -n "$j" ]; then
    curl -s -b "$D/$s.txt" -c "$D/$s.txt" -X "$m" "$GW$r" -H "X-XSRF-TOKEN: $(xsrf $s)" -H 'Content-Type: application/json' -d "$j" -w '\nHTTP %{http_code}\n'
  else
    curl -s -b "$D/$s.txt" -c "$D/$s.txt" -X "$m" "$GW$r" -H "X-XSRF-TOKEN: $(xsrf $s)" -w '\nHTTP %{http_code}\n'
  fi
}
