import React, { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { api } from './api'
import './style.css'

const format = value => Number(value).toLocaleString('ru-RU', {maximumFractionDigits: 2})
const roles = {manager: 'Руководитель', agronom: 'Агроном'}

function App() {
  const [role, setRole] = useState()
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [rows, setRows] = useState([])
  const [catalog, setCatalog] = useState(null)
  const [year, setYear] = useState('')
  const [crop, setCrop] = useState('')
  const [field, setField] = useState('')
  const [summary, setSummary] = useState([])
  const [adding, setAdding] = useState(false)
  const [notice, setNotice] = useState('')

  async function load() {
    const data = await api('catalog/')
    const list = await api('harvests/')
    setSummary(await api('summary/'))
    setCatalog(data)
    setRows(list)
  }

  async function session(method, payload) {
    setError('')
    setBusy(true)
    try {
      const auth = await api('session/', method, payload)
      if (auth.role) await load()
      else {setAdding(false); setNotice(''); setRows([]); setCatalog(null); setYear(''); setCrop(''); setField('')}
      setRole(auth.role)
    } catch (e) {
      setRole(null)
      setError(e.message)
    } finally {setBusy(false)}
  }
  useEffect(() => {session('GET')}, [])
  const brand = <div className="brand"><span>◩</span> Полевая книга</div>
  if (role === undefined) return <main>Загрузка журнала…</main>
  if (!role) return <div className="login">
    <article>{brand}<h1>Вход в журнал</h1>
      <p>Учебное хозяйство · ДЭ 24-24</p>
      <form onSubmit={e => {e.preventDefault(); session('POST', Object.fromEntries(new FormData(e.target)))}}>
        <label>Логин<input required name="username" autoComplete="username" /></label>
        <label>Пароль<input required name="password" type="password" autoComplete="current-password" /></label>
        {error && <p role="alert">{error}</p>}
        <button disabled={busy}>Войти</button>
      </form>
    </article>
    <div className="land" aria-hidden="true" />
  </div>

  const shown = rows.filter(r => (!year || r.year === +year) && (!crop || r.crop === +crop) && (!field || r.field === +field))
  const total = key => shown.reduce((sum,r) => sum + Number(r[key]), 0)
  const area = total('area')
  const current = catalog.seasons.find(s=>s.year === +year)
  const open = catalog.seasons.filter(s=>!s.closed)
  const selectedCrop = +crop || catalog.crops[0]?.id
  const chart = summary.filter(r=>r.crop === selectedCrop)
  const max = Math.max(1,...chart.map(r=>Number(r.rate)))
  async function act(path, data) {
    setError(''); setBusy(true); setNotice('')
    try {
      const result = await api(path,'POST',data)
      if (data) {
        setField(''); setYear(String(result.year)); setCrop(String(result.crop))
        setAdding(false)
        setNotice('Запись сохранена. Урожайность ' + format(result.rate) + ' ц/га.')
      } else setNotice('Сезон закрыт. Ввод новых записей заблокирован.')
      await load()
    } catch (e) {setError(e.message)}
    finally {setBusy(false)}
  }
  return <>
    <header>{brand}<div>{roles[role]}<button className="subtle" onClick={()=>session('DELETE')}>Выйти</button></div></header>
    <main>
      <div className="line"><div><small>УЧЕБНОЕ ХОЗЯЙСТВО</small><h1>Журнал уборки</h1></div>
        <button disabled={!open.length || busy} onClick={()=>{setAdding(!adding); setError(''); setNotice('')}}>
          {adding ? 'Отмена' : open.length ? '+ Добавить урожай' : 'Все сезоны закрыты'}</button>
      </div>
      {error && <p role="alert">{error}</p>}
      {notice && <p role="status">{notice}</p>}
      {adding && <form className="card" onSubmit={e=>{e.preventDefault(); act('harvests/',Object.fromEntries(new FormData(e.target)))}}>
        <h2>Новая запись</h2>
        <div className="editor">
          <label>Сезон<select name="season">{open.map(s=><option key={s.id} value={s.id}>{s.year}</option>)}</select></label>
          <label>Поле<select name="field" defaultValue={field || catalog.fields[0].id}>{catalog.fields.map(f=><option key={f.id} value={f.id}>{f.name} ({f.area} га)</option>)}</select></label>
          <label>Культура<select name="crop" defaultValue={selectedCrop}>{catalog.crops.map(c=><option key={c.id} value={c.id}>{c.name}</option>)}</select></label>
          <label>Убрано, га<input type="number" step="0.01" min="0.01" name="area" required /></label>
          <label>Сбор, ц<input type="number" step="0.01" min="0" name="mass" required /></label>
        </div><button disabled={busy}>Сохранить</button>
      </form>}
      <div className="filters">
        <select aria-label="Год" value={year} onChange={e=>setYear(e.target.value)}>
          <option value="">Все годы</option>{catalog.seasons.map(s=><option key={s.id} value={s.year}>{s.year} · {s.closed?'закрыт':'открыт'}</option>)}
        </select>
        <select aria-label="Культура" value={crop} onChange={e=>setCrop(e.target.value)}>
          <option value="">Все культуры</option>{catalog.crops.map(c=><option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
        <select aria-label="Поле" value={field} onChange={e=>setField(e.target.value)}>
          <option value="">Все поля</option>{catalog.fields.map(f=><option key={f.id} value={f.id}>{f.name}</option>)}
        </select>
        <button className="subtle" onClick={()=>{setYear('');setCrop('');setField('')}}>Сбросить</button>
        {role==='manager' && current && !current.closed && <button disabled={busy} onClick={()=>{
          if (confirm('Закрыть весь сезон ' + year + '? Добавлять записи больше не получится.')) act('seasons/'+current.id+'/close/')
        }}>Закрыть сезон {year}</button>}
      </div>
      <section className="stats">
        <div>Записей<strong>{shown.length}</strong></div>
        <div>Убранная площадь<strong>{format(area)} га</strong></div>
        <div>Валовой сбор<strong>{format(total('mass'))} ц</strong></div>
      </section>
      <div className="scroll"><table>
        <thead><tr>{['Год','Поле','Культура','Убрано, га','Сбор, ц','Урожайность, ц/га'].map(h=><th key={h}>{h}</th>)}</tr></thead>
        <tbody>{shown.map(r=><tr key={r.id}><td>{r.year}</td><td>{r.field_name}</td><td>{r.crop_name}</td>
          <td>{format(r.area)}</td><td>{format(r.mass)}</td><td><b>{format(r.rate)}</b></td></tr>)}</tbody>
      </table>{!shown.length && <p>Нет записей. Измените фильтры или добавьте урожай.</p>}</div>
      <section className="card"><h2>Урожайность по годам · {catalog.crops.find(c=>c.id===selectedCrop)?.name}</h2>
        <p>Все поля хозяйства за годы с данными. Выберите культуру над журналом. При выборе всех культур показана первая.</p>
        {chart.map(r=><div key={r.year} className="bar"><span>{r.year}</span><i style={{width:(Number(r.rate)/max*100)+'%'}}/><b>{format(r.rate)} ц/га</b></div>)}
        {!chart.length && <p>Нет данных</p>}
      </section>
    </main>
  </>
}

createRoot(document.getElementById('root')).render(<App />)
