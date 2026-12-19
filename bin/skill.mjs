#!/usr/bin/env node
// npm exec resolves this local bin when run inside a checkout of prism-reports.
import { cpSync, existsSync, lstatSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, renameSync, rmSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { homedir } from 'node:os'

const args = process.argv.slice(2)
const name = 'prism-reports'
const source = fileURLToPath(new URL('../skill/prism-reports/', import.meta.url))
const usage = 'npx skill add [Bwly999/prism-reports] [--global]'
if (!args.length || args.includes('--help') || args.includes('-h')) {
  console.log(usage + '\nInstall Prism in .agents/skills/prism-reports under this project or your home directory.')
  process.exit(0)
}
const command = args.shift()
const global = args.includes('--global') || args.includes('-g')
const positional = args.filter(v => !['--global', '-g', '-y', '--yes'].includes(v))
if (command !== 'add' || positional.length > 1 ||
    (positional.length && !['Bwly999/prism-reports', name, '.'].includes(positional[0]))) {
  console.error('Usage: ' + usage)
  process.exit(1)
}
function sameTree(a,b) {
  const stat = lstatSync(b)
  if (stat.isSymbolicLink()) return false
  if (lstatSync(a).isFile()) return stat.isFile() && readFileSync(a).equals(readFileSync(b))
  if (!stat.isDirectory()) return false
  const files = readdirSync(a).filter(f => f !== '__pycache__'), other = new Set(readdirSync(b).filter(f => f !== '__pycache__'))
  return files.length === other.size && files.every(f => other.has(f) && sameTree(join(a,f),join(b,f)))
}
const dest = join(global ? homedir() : process.cwd(), '.agents', 'skills', name)
if (existsSync(dest)) {
  if (sameTree(source, dest)) {
    console.log('Already installed: ' + dest)
    process.exit(0)
  }
  console.error('Existing installation differs. Left untouched: ' + dest)
  process.exit(1)
}
mkdirSync(dirname(dest), { recursive: true })
const temp = mkdtempSync(join(dirname(dest), '.prism-'))
try {
  cpSync(source, temp, { recursive: true, filter: path => !path.endsWith('__pycache__') })
  renameSync(temp, dest)
  console.log('Installed prism-reports: ' + dest)
} finally {
  rmSync(temp, { recursive: true, force: true })
}
