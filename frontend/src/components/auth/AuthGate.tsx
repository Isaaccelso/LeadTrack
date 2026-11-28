import { useEffect, useState, type FormEvent, type ReactNode } from "react"
import { ArrowRight, KeyRound, LoaderCircle, LockKeyhole, LogOut, UserRound } from "lucide-react"
import { useQueryClient } from "@tanstack/react-query"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"

type Status = { configurado: boolean; autenticado: boolean }

export function AuthGate({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient()
  const [status, setStatus] = useState<Status | null>(null)
  const [login, setLogin] = useState("")
  const [senha, setSenha] = useState("")
  const [erro, setErro] = useState("")
  const [enviando, setEnviando] = useState(false)

  async function atualizarStatus() {
    try {
      const response = await fetch("/api/auth/status")
      const dados = await response.json() as Status
      setStatus(dados)
    } catch {
      setErro("Não foi possível conectar ao servidor. Confira se o backend está em execução.")
      setStatus({ configurado: true, autenticado: false })
    }
  }

  useEffect(() => { void atualizarStatus() }, [])

  async function entrar(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setErro("")
    setEnviando(true)
    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ login, senha }),
      })
      const dados = await response.json()
      if (!response.ok) throw new Error(dados.erro || "Não foi possível entrar.")
      setSenha("")
      await atualizarStatus()
    } catch (error) {
      setErro(error instanceof Error ? error.message : "Não foi possível entrar.")
    } finally {
      setEnviando(false)
    }
  }

  async function sair() {
    await fetch("/api/auth/logout", { method: "POST" })
    queryClient.clear()
    setStatus({ configurado: true, autenticado: false })
  }

  if (!status) return <main className="auth-loading"><LoaderCircle className="size-5 animate-spin" aria-label="Carregando" /></main>

  if (status.autenticado) {
    return <>{children}<button className="auth-logout" type="button" onClick={() => void sair()} title="Sair"><LogOut className="size-4" /><span>Sair</span></button></>
  }

  return (
    <main className="auth-screen">
      <section className="auth-panel" aria-labelledby="auth-title">
        <div className="auth-brand">
          <img src="/logo-icon.svg" alt="" />
          <span>ProspectOS</span>
        </div>
        <div className="auth-rule" />
        <div className="auth-mark" aria-hidden="true"><LockKeyhole className="size-5" strokeWidth={1.8} /></div>
        <h1 id="auth-title">Seu espaço de prospecção.</h1>
        <p className="auth-intro">Entre para continuar acompanhando seus leads e oportunidades.</p>

        {!status.configurado ? (
          <div className="auth-config" role="alert">
            <strong>Configure o acesso para começar</strong>
            <p>Defina <code>PROSPECCAO_LOGIN</code> e <code>PROSPECCAO_SENHA</code> no arquivo <code>backend/.env</code> e reinicie o sistema.</p>
          </div>
        ) : (
          <form className="auth-form" onSubmit={entrar}>
            <label htmlFor="auth-login">Login</label>
            <div className="auth-input-wrap"><UserRound aria-hidden="true" /><Input id="auth-login" name="username" autoComplete="username" autoFocus required value={login} onChange={event => setLogin(event.target.value)} placeholder="Seu login" /></div>
            <label htmlFor="auth-password">Senha</label>
            <div className="auth-input-wrap"><KeyRound aria-hidden="true" /><Input id="auth-password" name="password" type="password" autoComplete="current-password" required value={senha} onChange={event => setSenha(event.target.value)} placeholder="Sua senha" /></div>
            {erro && <p className="auth-error" role="alert">{erro}</p>}
            <Button className="auth-submit" type="submit" disabled={enviando || !login || !senha}>
              {enviando ? <LoaderCircle className="animate-spin" /> : <>Entrar <ArrowRight /></>}
            </Button>
          </form>
        )}
        <p className="auth-footnote">Acesso privado · sem cadastro público</p>
      </section>
      <footer className="auth-footer">PROSPECTOS, RELAÇÕES E OPORTUNIDADES</footer>
    </main>
  )
}
