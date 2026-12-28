# Terrão FC

Jogo de futebol no navegador: monte um time com elencos de clubes brasileiros de 1950 a 2026 e de seleções das Copas do Mundo e dispute liga ou copa, sozinho ou com amigos.

- `docs/`: o site pronto (GitHub Pages). Não edite aqui: é gerado.
- `index.html`, `motor.js`: telas e regras. `elencos.json`, `continente.json`, `selecoes.json`: elencos. `selecoes.json` deriva do Fjelstul World Cup Database e da Wikipédia e está sob CC BY-SA 4.0.
- `online/`: a sala com amigos. `sala.js` (regras), `online.js` (telas e rede), `banco.sql` (tabelas e funções do Supabase).
- `dados/`: scripts que montaram os elencos. As fontes estão creditadas na tela inicial do jogo.

Gerar o site: `./online/montar-site.sh docs URL_DO_SUPABASE CHAVE_PUBLICA`

Testar: `node teste.js` e `node online/teste-sala.js`
