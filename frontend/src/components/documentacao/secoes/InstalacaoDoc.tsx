import {
  DocSection,
  DocH2,
  DocList,
  DocCallout,
  DocCode,
} from "@/components/documentacao/DocSection"

export function InstalacaoDoc() {
  return (
    <DocSection titulo="Instalação e requisitos">
      <DocCallout variante="warning">
        Esta ferramenta faz scraping do Google Maps e do Instagram, o que
        viola os Termos de Uso das duas plataformas. Use por sua conta e
        risco — a conta pessoal usada no Instagram pode ser bloqueada.
      </DocCallout>

      <DocH2>Requisitos</DocH2>
      <DocList>
        <li>
          <strong>Docker Engine e Docker Compose</strong> — executam a aplicação
          e o scraper em um container Linux. O painel pode ser aberto em um
          navegador em qualquer sistema operacional.
        </li>
      </DocList>

      <DocH2>Executar com Docker Compose</DocH2>
      <DocList>
        <li>
          Copie <DocCode>backend/.env.example</DocCode> para{" "}
          <DocCode>backend/.env</DocCode> e configure login, senha e a chave de
          sessão.
        </li>
        <li>
          Na raiz do projeto, rode{" "}
          <DocCode>docker compose up --build -d</DocCode>.
        </li>
        <li>
          Acesse <DocCode>http://localhost:5000</DocCode>. O volume{" "}
          <DocCode>prospectos-data</DocCode>, montado em <DocCode>/data</DocCode>,
          mantém os dados entre recriações do container.
        </li>
        <li>
          Configure chaves de IA e a conta do Instagram pela tela Configurações
          do painel.
        </li>
      </DocList>

      <DocH2>Executar no Dokploy</DocH2>
      <DocList>
        <li>
          Use o Dockerfile da raiz, a porta interna{" "}
          <DocCode>5000</DocCode> e um volume persistente montado em{" "}
          <DocCode>/data</DocCode>.
        </li>
        <li>
          Configure <DocCode>PROSPECCAO_LOGIN</DocCode>,{" "}
          <DocCode>PROSPECCAO_SENHA</DocCode> e{" "}
          <DocCode>PROSPECCAO_SECRET_KEY</DocCode> como variáveis do serviço.
        </li>
        <li>
          Com domínio HTTPS, configure{" "}
          <DocCode>PROSPECCAO_COOKIE_SECURE=true</DocCode>.
        </li>
      </DocList>
    </DocSection>
  )
}
