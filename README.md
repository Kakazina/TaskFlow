# TaskFlow — Gerenciador de tarefas

Protótipo acadêmico desenvolvido com abordagem Spec-Driven Development (SDD).

## Executar localmente
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Acesse http://localhost:5000. O endpoint `/health` retorna o estado da aplicação.

## Publicar no Render
1. Crie um repositório Git e envie os arquivos desta pasta.
2. No Render, escolha **New + > Blueprint** e conecte o repositório.
3. O Render lerá `render.yaml`; confirme a criação do serviço.
4. Após o deploy, copie a URL `https://...onrender.com` para a documentação.
5. Valide `/health` e a tela principal.

**Persistência:** o protótipo usa SQLite local. No plano gratuito do Render, o sistema de arquivos pode ser efêmero; para preservar dados após reinicializações/deploys, configure um disco persistente ou migre para PostgreSQL. O MVP não implementa autenticação multiusuário.

## Funcionalidades
- Criar tarefas com título, descrição, prioridade e prazo.
- Alterar status: Pendente, Em andamento e Concluída.
- Excluir tarefas com confirmação.
- Buscar por título/descrição e filtrar por status/prioridade.
- Indicadores de total, pendentes, em andamento e concluídas.
