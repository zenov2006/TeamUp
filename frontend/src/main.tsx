import React, { useState } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, NavLink, Routes, Route, Link } from 'react-router-dom'
import { Button, Theme } from '@radix-ui/themes'
import { Layers, Plus } from 'lucide-react'
import '@radix-ui/themes/styles.css'
import './style.css'
import { examples, type Project } from './data'
import { Board, Details, Publish, Missing } from './pages'

function useStored<T>(key: string, initial: T) {
  const [value, setValue] = useState<T>(() => JSON.parse(localStorage.getItem(key) ?? 'null') ?? initial)
  function save(next: T) {
    localStorage.setItem(key, JSON.stringify(next))
    setValue(next)
  }
  return [value, save] as const
}

function App() {
  const [projects, save] = useStored<Project[]>('teamup.projects', examples)
  const [sent, apply] = useStored<number[]>('teamup.sent', [])
  return <>
    <header><nav>
      <Link className="brand" to="/"><Layers color="#6245ec"/>TeamUp</Link>
      <NavLink to="/">Проекты</NavLink>
      <NavLink to="/applications">Мои заявки ({sent.length})</NavLink>
      <Button asChild size="3"><Link to="/new"><Plus size={18}/>Создать проект</Link></Button>
    </nav></header>
    <main><Routes>
      <Route path="/" element={<Board projects={projects}/>}/>
      <Route path="/applications" element={<Board key="sent" applications projects={projects.filter(p => sent.includes(p.id))}/>}/>
      <Route path="/new" element={<Publish add={p => save([p, ...projects])}/>}/>
      <Route path="/projects/:id" element={<Details projects={projects} sent={sent} apply={id => apply([...sent, id])}/>}/>
      <Route path="*" element={<Missing/>}/>
    </Routes></main>
  </>
}

createRoot(document.getElementById('root')!).render(
  <React.StrictMode><Theme accentColor="iris" radius="large"><BrowserRouter><App/></BrowserRouter></Theme></React.StrictMode>
)
