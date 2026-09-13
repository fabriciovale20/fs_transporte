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

Quando quiser usar MySQL, ajuste o `.env`:

- `USE_MYSQL=True`
- credenciais `MYSQL_*`

Para o MySQL funcionar, instale o driver `mysqlclient`.
