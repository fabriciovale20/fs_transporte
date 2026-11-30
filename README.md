# FS Transporte

Base inicial de uma plataforma de gestão para transportadora, construída com Django.

## Módulos iniciais

- Cadastro de motoristas
- Cadastro de veículos
- Faturamento mensal
- Folha de pagamento
- Abastecimento
- Despesas
- Ordem de serviço
- Aluguel de silo

## Perfis previstos

- Administrador
- Supervisor
- Motorista

## Rodando localmente

1. Crie e ative um ambiente virtual.
2. Instale as dependências com `pip install -r requirements.txt`.
3. Copie `.env.example` para `.env`.
4. Execute `python manage.py migrate`.
5. Execute `python manage.py seed_roles`.
6. Crie um usuário administrador com `python manage.py createsuperuser`.
7. Inicie o servidor com `python manage.py runserver`.

## Banco de dados

O projeto está preparado para rodar localmente com SQLite por padrão.

O projeto usa SQLite localmente e PostgreSQL quando recebe a variável `DATABASE_URL`.

## Publicação no Render

O arquivo `render.yaml` configura um serviço web Django, um banco PostgreSQL e um disco persistente para os documentos e fotos enviados pela plataforma. Ao criar um **Blueprint** no Render a partir deste repositório, o Render provisiona esses recursos e gera a variável `SECRET_KEY`.

O pacote Django principal do projeto se chama `config` (o arquivo WSGI está em `config/wsgi.py`). Em um serviço Render já criado manualmente, configure o **Build Command** como `bash build.sh` e o **Start Command** como `python -m gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`. O pacote `fs_transporte` mantém compatibilidade com serviços que ainda iniciam pelo caminho antigo `fs_transporte.wsgi`. O `Procfile` também declara o comando recomendado para plataformas que o utilizam.

Em um serviço Render criado manualmente, adicione também `SECRET_KEY` em **Environment** com um valor aleatório e privado, e defina `DEBUG` como `False`. O `render.yaml` gera `SECRET_KEY` automaticamente quando o serviço é criado ou sincronizado por um Blueprint; essa geração não acontece em serviços configurados manualmente.

O build executa `collectstatic`, aplica as migrações com `python manage.py migrate` e configura os grupos iniciais. O banco Render começa vazio; para criar o primeiro administrador, abra o Shell do serviço depois da publicação e execute:

```bash
python manage.py createsuperuser
```

O blueprint usa planos pagos para manter o banco e os arquivos persistentes. Confira os planos e valores exibidos no Render antes de aplicar o Blueprint. O plano gratuito de PostgreSQL tem prazo limitado e o serviço web gratuito não oferece disco persistente, por isso não é usado nesta configuração de produção.

### Dados locais e publicação do repositório

O banco `db.sqlite3` é apenas local e não é copiado para o PostgreSQL. Faça uma transferência de dados separada se precisar preservar os cadastros locais.

O banco SQLite foi versionado em commits anteriores. O `.gitignore` atualizado impede que ele volte a ser incluído, e sua remoção da versão atual do repositório deve preservar a cópia local. Porém, o arquivo continuará acessível nos commits antigos até que o histórico Git seja limpo. Não publique o histórico atual em um repositório público antes dessa limpeza. Se ele já foi publicado, trate os dados desse banco como expostos.

Nunca coloque o `.env` ou credenciais reais no Git. Em desenvolvimento local, copie `.env.example` para `.env`; em produção, mantenha os segredos nas variáveis de ambiente do Render.
