# RN Agropecuaria - hospedagem com banco de dados

Este site agora pode rodar com backend Python e banco SQLite.

## Como iniciar localmente

```powershell
python server.py
```

Abra:

```text
http://127.0.0.1:8000/index.html
http://127.0.0.1:8000/admin.html
```

## Como hospedar

Suba todos os arquivos do projeto, incluindo:

- `server.py`
- `index.html`
- `admin.html`
- `whatsapp.html`
- `style.css`
- pasta `js`
- imagens `.jpg`, `.png`, `.webp`

Configure a hospedagem como aplicação Python e use o comando:

```bash
python server.py
```

Se a hospedagem pedir porta, o servidor usa automaticamente a variável `PORT`.

## Senha para salvar no banco

Para proteger a gravação no banco, configure a variável de ambiente:

```text
ADMIN_PASSWORD=sua-senha
```

Use a mesma senha na tela do admin.

## Banco de dados

O banco `rn_agropecuaria.db` é criado automaticamente no servidor quando os produtos forem salvos.

No admin, ao editar/adicionar/desativar produtos, o sistema salva no SQLite quando o site estiver rodando pelo `server.py`.

O botão `Baixar produtos.json` continua disponível como cópia de segurança.
