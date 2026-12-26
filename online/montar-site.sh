#!/bin/bash
# Junta o site: ./montar-site.sh PASTA URL_DO_SUPABASE CHAVE_PUBLICA
set -e; o=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"
cp "$o"/../{motor.js,elencos.json,continente.json} "$o"/{sala.js,online.js} "$1"/
printf 'window.TERRAO = { url: "%s", chave: "%s" };\n' "$2" "$3" > "$1/config.js"
python3 - "$o/../index.html" "$1/index.html" <<'P'
import sys; s=open(sys.argv[1]).read(); a='<script src="motor.js"></script>'; assert s.count(a)==1
s=s.replace(a,a+'\n<script src="config.js"></script>\n<script src="sala.js"></script>\n<script src="online.js"></script>')
s=s.replace('<meta name="claude:search" content="Jogo solo','<meta name="description" content="Jogo',1); open(sys.argv[2],'w').write(s)
P
