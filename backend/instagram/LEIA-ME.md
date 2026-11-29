# Canal Instagram

O canal Instagram é operado pelo painel web e executado pelo container Linux do LeadTrack. Acesse Configurações → Conta do Instagram para autenticar a conta, incluindo o código 2FA quando solicitado. A senha é usada para criar a sessão e não é mantida pelo formulário.

A sessão autenticada é utilizada para ler comentários de posts e enriquecer perfis. A automação usa uma conta pessoal e pode provocar checkpoint ou bloqueio temporário ou permanente. Use uma conta secundária, opere com moderação e nunca compartilhe arquivos de sessão.

O estado do Instagram deve permanecer no volume persistente do serviço. Faça backup do volume junto com o banco e restrinja o acesso aos backups, pois eles podem conter dados de sessão.

Os scripts de apoio desta pasta fazem parte do código do backend. Para operações de manutenção, execute-os dentro do container em execução, por exemplo:

    docker compose exec prospectos python instagram/login.py SEU_USUARIO

Prefira o login pelo painel, que conduz a autenticação e a verificação de dois fatores pela interface.
