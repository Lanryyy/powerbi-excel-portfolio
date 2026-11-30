# Regras para agentes — Portfólio Freelancer

Repositório **público**. Todas as empresas são fictícias e todos os dados são sintéticos.

1. Nunca copiar dados, prints, `.pbix`, logos, nomes de pessoas/empresas, caminhos de rede, IDs de workspace ou nomes internos de projetos anteriores. Só código e layout, reescritos e renomeados.
2. Antes de qualquer commit: `python -I -B shared/tools/varrer_confidenciais.py` e `python -I -B shared/tools/verificar_arquivos.py` devem terminar com zero ocorrências/falhas.
3. A lista de termos proibidos fica fora do repositório (`%USERPROFILE%\.config\portfolio-freelancer\termos-proibidos.txt`); nunca a copie para cá.
4. Commits locais, em português, com o e-mail *noreply* já configurado neste repositório. Sem `push`, `pull`, `fetch` ou remote sem pedido explícito.
5. Dados sempre por geradores com semente fixa e `gabarito.json`; nada digitado à mão.
6. Fluxo: plano → protótipo → aprovação do usuário → implementação por etapas, com revisão do diff antes de cada commit. Ver `_brief/report-spec.md`.
7. Power BI Desktop fechado durante edições externas de PBIR, TMDL e Power Query.
8. Python: sem Python no PATH; usar o 3.12 do runtime do Codex, com `-I -B`.
