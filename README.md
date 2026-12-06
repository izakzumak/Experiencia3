# Sal da Terra: cadastro e chamada

MVP web para a ONG Sal da Terra (Petrópolis, RJ). Substitui as fichas de papel de matrícula e presença por um cadastro único de cada criança, uma chamada por turma em poucas telas e um relatório de atendimento gerado dos mesmos registros.

<<<<<<< HEAD
Projeto da Experiência Prática II (Projeto de Software). **Todos os dados de demonstração são fictícios.**
=======
Projeto da Experiência Prática (Disciplina: Projeto de Software). 
>>>>>>> 86aaaa48aacd78e9d1f08e151e6a9afba90d7de8

## O que o sistema faz

| Requisito | Situação | Onde está |
|---|---|---|
| RF01 Login e perfis (gestor e professor) | Implementado | `contas/`, `contas/permissoes.py` |
| RF02 Cadastro de criança, responsável e matrícula, com consentimento | Implementado | `ong/services/matriculas.py`, `ong/forms.py` |
| RF03 Alerta de duplicidade (nome + data de nascimento) | Implementado | `ong/services/matriculas.py` |
| RF04 Chamada por turma e data | Implementado | `ong/services/presencas.py` |
| RF05 Relatório de frequência por período e turma | Implementado | `ong/services/relatorios.py` |
| RF06 Exportação em CSV (desejável) | Não implementado | evolução |
| RF07 Encerrar matrícula e inativar criança (desejável) | Parcial: possível pelo painel `/admin/` | evolução |

## Arquitetura (monolítica em camadas)

```
Apresentação  ->  ong/views.py, ong/forms.py, templates/, static/
Regras        ->  ong/services/  (matriculas, presencas, relatorios)
Dados         ->  ong/models.py, contas/models.py (ORM do Django + PostgreSQL)
```

A tela só chama os serviços. As regras não conhecem HTTP nem HTML. Os modelos guardam as restrições de integridade (uma presença por matrícula e data, uma matrícula ativa por criança e turma).

## Estrutura de pastas

```
sal-da-terra/
├── config/            configurações, URLs, middleware de CSP
├── contas/            Usuario (e-mail + perfil), permissões, login/logout
├── ong/
│   ├── models.py      Responsavel, Crianca, Turma, Matricula, Presenca
│   ├── services/      regras de negócio
│   ├── views.py       telas
│   ├── forms.py       validação no servidor
│   └── management/commands/seed_demo.py   dados fictícios
├── templates/         telas (base, login, início, chamada, matrícula, relatório)
├── static/css/        Bootstrap 5.3.9 (local) e app.css
├── tests/             32 testes automatizados (pytest)
├── requirements.txt / requirements-dev.txt
├── .env.example
└── .github/workflows/testes.yml
```

## Como rodar no seu computador

Pré-requisito: Python 3.12.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

export DEBUG=1                     # Windows (PowerShell): $env:DEBUG="1"
python manage.py migrate
python manage.py seed_demo --senha "uma-senha-com-10-ou-mais-caracteres"
python manage.py runserver
```

Abra http://127.0.0.1:8000/ e entre com `gestora@exemplo.org` (vê tudo) ou `professora@exemplo.org` (vê só a chamada da própria turma), usando a senha escolhida no comando acima.

Sem `DATABASE_URL`, o projeto usa SQLite local, só para desenvolvimento.

## Testes

```bash
python -m pytest
```

Cobrem: senha guardada como hash PBKDF2, login válido e inválido, bloqueio na sexta tentativa errada, acesso sem login, permissões por perfil, texto com `<script>` exibido como texto, entrada com texto de injeção de SQL, consentimento obrigatório, alerta de duplicidade (com e sem confirmação), chamada (atualiza sem duplicar, recusa data futura) e cálculo da frequência.

## Variáveis de ambiente (produção)

Veja `.env.example`. Os segredos nunca vão para o repositório.

| Variável | Função |
|---|---|
| `SECRET_KEY` | Chave secreta do Django (obrigatória) |
| `DEBUG` | `0` em produção |
| `ALLOWED_HOSTS` | Domínios permitidos, separados por vírgula |
| `CSRF_TRUSTED_ORIGINS` | Origens HTTPS confiáveis |
| `DATABASE_URL` | `postgres://usuario:senha@host:5432/banco` |
| `DB_SSLMODE` | Padrão `require` |

Implantação em hospedagem para Python: instale `requirements.txt`, rode `python manage.py migrate` e `python manage.py collectstatic --noinput`, e inicie com `gunicorn config.wsgi`. O `Procfile` já traz esses comandos. Crie o primeiro gestor com `python manage.py createsuperuser`. Confira os limites do plano gratuito (suspensão por inatividade, armazenamento e backups) antes de escolher o serviço.

## Segurança (resumo)

- Senhas com PBKDF2 e salt; mínimo de 10 caracteres e validadores do Django.
- Bloqueio por 15 minutos após 5 tentativas de login falhas (django-axes).
- Sessão com cookies `HttpOnly` e `Secure`, expiração por inatividade de 30 minutos.
- Autorização conferida no servidor em cada tela; o professor só acessa as próprias turmas.
- ORM do Django (consultas parametrizadas), autoescape dos templates e `Content-Security-Policy` restritiva.
- Dados mínimos: sem CPF, RG, endereço, foto ou dados de saúde.
- `python manage.py check --deploy` com as variáveis de produção deve ficar sem alertas relevantes.

## Limitações conhecidas

- A duplicidade usa nome e data de nascimento; homônimos exigem confirmação do gestor.
- Não há recuperação de senha por e-mail: o gestor redefine pelo painel `/admin/`.
- Relatório só em tela (sem CSV ou PDF).
- Não substitui a análise de conformidade com a LGPD pela ONG.

## Licença

<<<<<<< HEAD
Defina a licença antes de tornar o repositório público.
=======
Domínio público
>>>>>>> 86aaaa48aacd78e9d1f08e151e6a9afba90d7de8
>>>>>>>
>>>>>>> ## Estrutura do Projeto

O projeto Sal da Terra está organizado em módulos para facilitar a manutenção e a evolução do sistema.

- **config/**: arquivos de configuração e gerenciamento do projeto Django.
- **contas/**: módulo relacionado ao gerenciamento de contas e permissões de acesso.
- **ong/**: módulo principal, responsável pelas funcionalidades de gestão da organização.
- **static/**: arquivos estáticos, como folhas de estilo CSS.
- **templates/**: modelos HTML utilizados na interface do sistema.
- **tests/**: testes automatizados para verificar o funcionamento e a segurança das funcionalidades.

## Tecnologias Utilizadas

- Python
- Django
- HTML
- CSS
- Pytest

## Testes

O projeto possui uma estrutura de testes automatizados para auxiliar na verificação das funcionalidades e na identificação de possíveis problemas durante o desenvolvimento.
