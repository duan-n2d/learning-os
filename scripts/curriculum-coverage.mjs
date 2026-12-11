#!/usr/bin/env node
// Structural curriculum audit. Counts are signals for editorial review, not learning outcomes.
import { readFileSync, readdirSync, existsSync, mkdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { parse } from 'yaml'

const root = join(import.meta.dirname, '..')
const tracksRoot = join(root, 'content', 'tracks')
const read = (path) => readFileSync(path, 'utf8').replace(/^\uFEFF/, '')
const yaml = (path) => parse(read(path)) ?? {}
const files = (dir, suffix) => existsSync(dir) ? readdirSync(dir).filter((name) => name.endsWith(suffix)).sort().map((name) => join(dir, name)) : []
const articleMeta = (path) => {
  const match = /^---\r?\n([\s\S]*?)\r?\n---/.exec(read(path))
  return match ? parse(match[1]) ?? {} : {}
}
const ratio = (a, b) => b ? `${a}/${b}` : '0/0'

export function auditCurriculum(base = tracksRoot) {
  const rows = []
  for (const id of readdirSync(base).filter((name) => existsSync(join(base, name, 'track.yaml'))).sort()) {
    const dir = join(base, id)
    const track = yaml(join(dir, 'track.yaml'))
    const pathFile = join(dir, 'path.yaml')
    const chapters = existsSync(pathFile) ? yaml(pathFile).chapters ?? [] : []
    const lessons = chapters.flatMap((chapter) => chapter.lessons ?? [])
    const articles = files(join(dir, 'library'), '.md').map((path) => ({ path, meta: articleMeta(path) }))
    const learn = files(join(dir, 'learn'), '.yaml').map((path) => ({ path, doc: yaml(path) }))
    const decks = files(join(dir, 'decks'), '.yaml').map((path) => ({ path, doc: yaml(path) }))
    const banks = files(join(dir, 'questions'), '.yaml').map((path) => ({ path, doc: yaml(path) }))
    const questions = banks.flatMap(({ path, doc }) => (doc.questions ?? []).map((question) => ({ path, question, linked: !!(doc.concepts?.length || question.concepts?.length) })))
    const domains = new Set(banks.flatMap(({ doc }) => (doc.questions ?? []).map((question) => String(question.domain ?? doc.domain ?? 'general'))))
    const articleSlugs = new Set(articles.map(({ path }) => path.split(/[\\/]/).at(-1).replace(/\.md$/, '')))
    const missingArticles = []
    for (const lesson of lessons) for (const resource of lesson.resources ?? []) {
      const match = /^\/library\/([^/]+)\/([^/?#]+)/.exec(resource.url ?? '')
      if (match && match[1] === id && !articleSlugs.has(match[2])) missingArticles.push(`${lesson.id}: ${resource.url}`)
    }
    const levels = [...new Set(articles.map(({ meta }) => meta.level).filter(Boolean))].sort()
    rows.push({
      id, name: track.name ?? id, kind: track.kind ?? '', levels,
      chapters: chapters.length, path_lessons: lessons.length,
      guided_lessons: lessons.filter((lesson) => String(lesson.guide ?? '').trim().length >= 80).length,
      practice_linked_lessons: lessons.filter((lesson) => lesson.deck || lesson.learn || (lesson.resources ?? []).length || /\/learn\/[a-z0-9-]+\/[a-z0-9-]+/.test(String(lesson.guide ?? ''))).length,
      assessed_lessons: lessons.filter((lesson) => lesson.domain && domains.has(String(lesson.domain))).length,
      articles: articles.length, annotated_articles: articles.filter(({ meta }) => meta.concepts?.length).length,
      step_lessons: learn.length, step_objectives: learn.filter(({ doc }) => doc.learn?.length).length,
      step_checks: learn.filter(({ doc }) => doc.check?.length).length,
      decks: decks.length, cards: decks.reduce((n, { doc }) => n + (doc.cards?.length ?? 0), 0),
      questions: questions.length, objective_questions: questions.filter(({ question }) => question.type !== 'essay').length,
      essay_questions: questions.filter(({ question }) => question.type === 'essay').length,
      explained_questions: questions.filter(({ question }) => String(question.explanation ?? '').trim().length >= 25).length,
      annotated_questions: questions.filter(({ linked }) => linked).length,
      essay_rubrics: questions.filter(({ question }) => question.type === 'essay' && String(question.answer ?? '').trim().length >= 80).length,
      missing_articles: missingArticles,
    })
  }
  return rows
}

export function coverageMarkdown(rows) {
  const lines = [
    '# Độ phủ cấu trúc giáo trình Learning OS',
    '',
    'Báo cáo kiểm kê từ nội dung trong Git. Các tỷ lệ dưới đây **không đo chất lượng sư phạm hay năng lực người học**; chúng chỉ chỉ ra nơi cần người biên tập đọc và thử bài.',
    '',
    '| Track | Bài có guide | Bài nối thực hành | Bài nối domain kiểm tra | Câu có giải thích | Câu gắn concept | Bài học từng bước | Bài đọc |',
    '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |',
    ...rows.map((r) => `| ${r.name} (\`${r.id}\`) | ${ratio(r.guided_lessons, r.path_lessons)} | ${ratio(r.practice_linked_lessons, r.path_lessons)} | ${ratio(r.assessed_lessons, r.path_lessons)} | ${ratio(r.explained_questions, r.questions)} | ${ratio(r.annotated_questions, r.questions)} | ${r.step_lessons} | ${r.articles} |`),
    '',
    '## Việc cần kiểm tra theo track',
    '',
  ]
  for (const r of rows) {
    const gaps = []
    if (!r.path_lessons) gaps.push('Chưa có path bài học; xác định lộ trình và mốc kiểm tra trước khi gọi track này là giáo trình hoàn chỉnh.')
    if (r.path_lessons && r.assessed_lessons < r.path_lessons) gaps.push(`${r.path_lessons - r.assessed_lessons} bài path chưa nối tới domain câu hỏi có sẵn; kiểm tra xem bài nào cần bài thực hành thay cho quiz.`)
    if (r.questions && r.annotated_questions < r.questions) gaps.push(`${r.questions - r.annotated_questions} câu chưa gắn concept; ưu tiên các câu hay sai và nội dung cốt lõi.`)
    if (r.essay_questions && r.essay_rubrics < r.essay_questions) gaps.push(`${r.essay_questions - r.essay_rubrics} câu viết chưa có rubric đủ chi tiết để chấm lại nhất quán.`)
    if (r.step_lessons && r.step_checks < r.step_lessons) gaps.push(`${r.step_lessons - r.step_checks} bài từng bước chưa có trường kiểm tra rõ ràng; đọc lại cách học viên chứng minh đã hiểu.`)
    if (r.missing_articles.length) gaps.push(`Liên kết bài đọc không khớp file: ${r.missing_articles.join('; ')}.`)
    if (!gaps.length) gaps.push('Cấu trúc cơ bản đã có; cần kiểm thử nội dung, độ khó và khả năng vận dụng với người học thật.')
    lines.push(`### ${r.name} (\`${r.id}\`)`, '', `Bậc bài đọc ghi nhận: ${r.levels.join(', ') || 'chưa ghi'}; ${r.cards} thẻ, ${r.objective_questions} câu khách quan, ${r.essay_questions} câu viết.`, '', ...gaps.map((g) => `- ${g}`), '')
  }
  lines.push('## Quy trình kiểm duyệt', '', 'Với mỗi track, chọn một bài đầu vào, một bài khó và một mốc cuối. Làm bài như người học; đối chiếu mục tiêu, kiến thức tiên quyết, ví dụ, bài thực hành, rubric, đáp án và đường học lại sau lỗi. Ghi lỗi có bước tái hiện trước khi sửa/seed production.', '')
  return lines.join('\n')
}

if (process.argv[1] && import.meta.url === new URL(`file:///${process.argv[1].replace(/\\/g, '/')}`).href) {
  const rows = auditCurriculum()
  const markdown = coverageMarkdown(rows)
  const target = join(root, 'docs', 'audits', '2026-12-11-curriculum-coverage.md')
  if (process.argv.includes('--check')) {
    if (readFileSync(target, 'utf8') !== markdown) {
      console.error('Curriculum coverage report is stale. Run npm run content:coverage.')
      process.exitCode = 1
    } else console.log('Curriculum coverage report is current.')
  } else if (process.argv.includes('--write')) {
    mkdirSync(join(root, 'docs', 'audits'), { recursive: true })
    writeFileSync(target, markdown)
    console.log(target)
  } else console.log(markdown)
}
