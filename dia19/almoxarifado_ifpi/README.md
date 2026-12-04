# Sistema de Almoxarifado — IFPI Campus Pedro II

Sistema web desenvolvido em **Django** e **SQLite** para controle de estoque, solicitações de materiais por setor e registro auditável de entradas e saídas.

## Integrantes da Equipe
- [Nome do Integrante 1]
- [Nome do Integrante 2]
- [Nome do Integrante 3]

---

## Como Instalar e Executar

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Aplicar migrações do banco de dados
python manage.py migrate

# 4. Popular o banco com contas e dados fictícios
python manage.py popular_dados

# 5. Iniciar o servidor
python manage.py runserver
```

Acesse no navegador: `http://127.0.0.1:8000/`

---

## Contas Fictícias Disponíveis

| Perfil | Usuário | Senha | Setor de Lotação |
| :--- | :--- | :--- | :--- |
| **Gerência** | `gerente` | `ifpi1234` | ALMOX - Almoxarifado Central |
| **Solicitante 1** | `solicitante1` | `ifpi1234` | COINFO - Coordenação de Informática |
| **Solicitante 2** | `solicitante2` | `ifpi1234` | SECAD - Secretaria Acadêmica |

---

## Roteiro para Reproduzir a Demonstração Obrigatória

1. **Cadastro e Entrada Inicial:**
   - Acesse com `gerente` (`ifpi1234`).
   - Vá em **Novo Material**, cadastre `Resma de papel A4` (código `MAT-001`, categoria `Expediente`, unidade `Resma`).
   - Vá em **Registrar Entrada** e lance `1` unidade para `Resma de papel A4`. Verifique no catálogo que o saldo é `1` e o status é **Disponível**.

2. **Dupla Solicitação sem Baixa Imediata:**
   - Entre com `solicitante1` (`ifpi1234`), vá em **Solicitar Material** e peça `1` unidade de `Resma de papel A4`.
   - Entre com `solicitante2` (`ifpi1234`), peça `1` unidade de `Resma de papel A4`.
   - Observe em **Meus Pedidos** que cada solicitante visualiza exclusivamente o seu próprio pedido, e no **Catálogo** o saldo continua em `1`.

3. **Atendimento do Primeiro Pedido:**
   - Entre com `gerente` e acesse **Atender Pedidos**.
   - Clique em **Atender e Dar Baixa** no pedido de `solicitante1`.
   - Verifique no catálogo que o saldo foi para `0` (**Sem estoque**) e em **Histórico E/S** que constam o solicitante, seu setor (`COINFO`) e o gerente responsável pela saída.

4. **Bloqueio por Saldo Insuficiente:**
   - Ainda como `gerente`, tente clicar em **Atender e Dar Baixa** no pedido de `solicitante2`.
   - O sistema exibirá uma mensagem de erro informando saldo insuficiente, manterá o saldo em `0` e deixará o pedido como **Pendente**.

5. **Reposição e Atendimento Restante:**
   - Vá em **Registrar Entrada**, adicione `1` unidade de `Resma de papel A4`.
   - Confirme a disponibilidade no catálogo e retorne a **Atender Pedidos** para atender o pedido de `solicitante2`.

6. **Teste de Controle de Acesso (Segurança):**
   - Entre como `solicitante1` e tente acessar diretamente na barra de endereços `http://127.0.0.1:8000/gerencia/pedidos/` ou `http://127.0.0.1:8000/gerencia/entradas/nova/`.
   - O servidor bloqueará o acesso retornando erro **403 Forbidden**.

---

## Registro do Teste de Usabilidade com Outra Equipe
- **Dificuldade observada:** Durante o teste sem instruções, a outra equipe demorou a encontrar o botão para solicitar um item específico diretamente a partir da tela inicial de consulta.
- **Ajuste realizado:** Adicionamos o botão verde **Solicitar** diretamente em cada linha da tabela do **Catálogo de Materiais**, pré-selecionando automaticamente o item no formulário de pedido.
