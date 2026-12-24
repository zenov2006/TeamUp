import { useState, type FormEvent } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { Button, TextField, TextArea } from '@radix-ui/themes'
import { ArrowUpRight, Search, Map, BookOpen, AudioLines, CalendarDays, Camera, GraduationCap } from 'lucide-react'
import type { Project } from './data'

function Card({project, applied}: {project: Project, applied: boolean}) {
  const index = (project.id - 1) % 6
  const Icon = [Map, BookOpen, AudioLines, CalendarDays, Camera, GraduationCap][index]
  return <Link className="card" to={'/projects/' + project.id}>
    <div className="row"><i style={{background: ['#ddd9ff','#ffdfbb','#b7f0dd','#ffcedc','#cce6ff','#f9edab'][index]}}><Icon/></i>
      <small>{applied ? 'Заявка отправлена' : 'Идёт набор'}</small><ArrowUpRight size={19}/></div>
    <h2>{project.title}</h2><p>{project.description}</p>
    <div>{project.tags.map(tag => <span className="tag" key={tag}>{tag}</span>)}</div>
    <footer>{applied ? 'Ваша роль' : 'Ищем'} · <b>{project.role}</b></footer>
  </Link>
}

export function Board({projects, applications = false}: {projects: Project[], applications?: boolean}) {
  const [query, search] = useState('')
  const [filter, choose] = useState('')
  const visible = projects.filter(p => (!filter || p.tags.includes(filter)) &&
    [p.title, p.role, ...p.tags].join(' ').toLowerCase().includes(query.trim().toLowerCase()))
  return <>
    <h1>{applications ? 'Мои заявки' : 'Доска проектов'}</h1>
    <p>{applications ? 'Здесь собраны проекты, в которые вы подали заявку.' : 'Найдите команду по интересам или соберите свою.'}</p>
    {!applications && <section>
      <TextField.Root size="3" placeholder="Поиск по названию, роли или тегу" value={query} onChange={e => search(e.target.value)}>
        <TextField.Slot><Search size={18}/></TextField.Slot>
      </TextField.Root>
      <div className="filters">{['', 'React', 'Python', 'Figma', 'ML'].map(tag =>
        <Button radius="full" key={tag} variant={filter === tag ? 'solid' : 'surface'} onClick={() => choose(tag)}>{tag || 'Все'}</Button>)}</div>
    </section>}
    <div className="grid">{visible.map(p => <Card project={p} applied={applications} key={p.id}/>)}</div>
    {!visible.length && <p>{applications ? <Link to="/">Выбрать первый проект →</Link> : 'Совпадений нет. Попробуйте другой тег или запрос.'}</p>}
  </>
}

export function Missing() {
  return <><h1>Страница не найдена</h1><Link to="/">На доску проектов</Link></>
}

export function Details({projects, sent, apply}: {projects: Project[], sent: number[], apply: (id: number) => void}) {
  const {id} = useParams()
  const project = projects.find(p => String(p.id) === id)
  if (!project) return <Missing/>
  return <article>
    <Link to="/">← Все проекты</Link>
    <h1>{project.title}</h1>
    {project.tags.map(tag => <span className="tag" key={tag}>{tag}</span>)}
    <p>{project.description}</p><h2>Открытая роль</h2><p>{project.role}</p>
    {sent.includes(project.id) ? <Link to="/applications">Заявка отправлена · Мои заявки →</Link> :
      <Button size="3" onClick={() => apply(project.id)}>Подать заявку</Button>}
  </article>
}

export function Publish({add}: {add: (p: Project) => void}) {
  const navigate = useNavigate()
  const [error, setError] = useState('')
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const field = (name: string) => String(form.get(name)).trim()
    const title = field('title'), description = field('description'), role = field('role')
    const tags = [...new Set(field('tags').split(',').map(t => t.trim()).filter(Boolean))]
    if (!title || !description || !role || !tags.length || tags.length > 6 || tags.some(t => t.length > 24))
      return setError('Заполните все поля и укажите от 1 до 6 тегов длиной до 24 символов.')
    add({id: Date.now(), title, description, tags, role})
    navigate('/')
  }
  return <article><Link to="/">← Все проекты</Link><h1>Новый проект</h1>
    <form onSubmit={submit}>
      <label>Название<TextField.Root name="title" required maxLength={80}/></label>
      <label>Описание<TextArea name="description" rows={4} required maxLength={1000}/></label>
      <label>Кого ищете?<TextField.Root name="role" required maxLength={60}/></label>
      <label>Теги через запятую<TextField.Root name="tags" placeholder="React, Python" required/></label>
      {error && <div role="alert">{error}</div>}<Button size="3">Опубликовать</Button>
    </form></article>
}
