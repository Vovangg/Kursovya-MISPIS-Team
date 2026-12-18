let csrf = ''
export async function api(path, method = 'GET', body) {
  const res = await fetch('/api/' + path, {
    method,
    headers: {'Content-Type':'application/json', 'X-CSRFToken':csrf},
    body: body ? JSON.stringify(body) : undefined
  })
  const data = await res.json().catch(() => null)
  if (!data) throw new Error('Проверьте запуск сервера и обновите страницу.')
  if (!res.ok) throw new Error(Object.values(data).flat().join(' '))
  if (data.csrf) csrf = data.csrf
  return data
}
