export type Project = {
  id: number
  title: string
  description: string
  tags: string[]
  role: string
}

export const examples: Project[] = [
  {id: 1, title: 'Campus Map', description: 'Строим маршруты между аудиториями и отмечаем тихие места для учёбы.', tags: ['React', 'Maps'], role: 'Frontend-разработчик'},
  {id: 2, title: 'Вторая полка', description: 'Помогаем студентам обмениваться учебниками прямо в кампусе.', tags: ['Figma', 'UX'], role: 'UX/UI-дизайнер'},
  {id: 3, title: 'AudioNote', description: 'Превращаем записи лекций в конспекты с поиском по ключевым словам.', tags: ['Python', 'ML'], role: 'ML-инженер'},
  {id: 4, title: 'Смена', description: 'Делаем расписание дежурств с обменом сменами для волонтёров.', tags: ['Python', 'FastAPI'], role: 'Backend-разработчик'},
  {id: 5, title: 'Город в кадре', description: 'Собираем архив уличных фотографий с привязкой к карте города.', tags: ['React', 'Figma'], role: 'Дизайнер'},
  {id: 6, title: 'Study Buddy', description: 'Подбираем напарников для подготовки к экзаменам по общим предметам.', tags: ['React', 'TypeScript'], role: 'Frontend-разработчик'}
]
