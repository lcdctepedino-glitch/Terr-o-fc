# Terrão FC

Jogo de futebol no navegador: monte um time com elencos do Brasileirão de 1980 a 2026 e dispute liga ou copa, sozinho ou com amigos.

- `docs/`: o site pronto (GitHub Pages). Não edite aqui: é gerado.
- `index.html`, `motor.js`: telas e regras. `elencos.json`, `continente.json`: elencos.
- `online/`: a sala com amigos. `sala.js` (regras), `online.js` (telas e rede), `banco.sql` (tabelas e funções do Supabase).
- `dados/`: scripts que montaram os elencos. As fontes estão creditadas na tela inicial do jogo.

Gerar o site: `./online/montar-site.sh docs URL_DO_SUPABASE CHAVE_PUBLICA`

Testar: `node teste.js` e `node online/teste-sala.js`
