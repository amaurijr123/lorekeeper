# LoreKeeper

Uma aplicação web FastAPI + SQLModel que atua como um Assistente de Mestre de Jogo (Game Master) com IA para criar aventuras de RPG.

## Funcionalidades

- **Gerenciamento de Campanhas**: Crie campanhas e defina o Cânone (Lore) do seu mundo.
- **Geração de Aventuras**: Gere aventuras _one-shot_ completas com base em um formulário de briefing.
- **Integração com IA**: Utiliza **LangChain** e **LangGraph** para orquestrar a geração de conteúdo. Suporta OpenRouter ou um _Mock Provider_ (embutido) para testes gratuitos.
- **Iteração**: Revise aventuras com instruções específicas (ex: "Torne o clima mais sombrio", "Adicione um dragão").
- **Revisão e Exportação**: Visualize o guia gerado e os dados estruturados, e faça o download como ZIP.

## Configuração e Instalação

### Pré-requisitos

- Python 3.11+
- Virtualenv (recomendado)

### Instalação

1. Clone o repositório.
2. Crie o ambiente virtual:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```
3. Instale as dependências:

   ```bash
   # Via pip diretamente
   pip install -r requirements.txt

   # OU via Makefile
   make install
   ```

4. Configure o Ambiente:
   - Copie `.env.example` para `.env`
   - Se tiver uma chave da OpenAI, adicione-a: `OPENAI_API_KEY=sk-...`
   - Se deixar vazio, o sistema usará o **MockProvider** (útil para testes sem custo).

### Executando a Aplicação

Inicie o servidor localmente:

```bash
# Via comando direto
uvicorn app.main:app --reload

# OU via Makefile
make run
```

Abra seu navegador em **http://127.0.0.1:8000**.

### Executando Testes

Para rodar os testes automatizados:

```bash
# Via pytest
pytest

# OU via Makefile
make test
```

## Estrutura do Projeto

- `app/main.py`: Ponto de entrada da aplicação FastAPI.
- `app/models.py`: Tabelas do banco de dados (SQLModel).
- `app/services/llm`: Lógica do Agente de IA (usando **LangGraph** e **LangChain**) e provedores (OpenAI/Mock).
- `app/templates`: Templates HTML (Jinja2).
- `app/static`: Arquivos estáticos (CSS, JS, imagens).

## Como Usar

1. Vá para a Home e crie uma **Campanha**.
2. (Opcional) Edite o **Cânone** no Painel da Campanha.
3. Clique em **"New Adventure"**.
4. Preencha o briefing (Tom, Nível, Estilo).
5. Aguarde a geração (~30s para OpenAI, instantâneo para Mock).
6. Veja o resultado. Use as abas para ver dados estruturados (NPCs, Cenas).
7. Se necessário, digite uma instrução em **"Iterate / Revise"** e clique em Revisar.
8. Exporte a versão final usando o botão **"Export ZIP"**.
