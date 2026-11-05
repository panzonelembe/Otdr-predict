'use client'

import { ChevronDown, Search, X } from 'lucide-react'
import { cn } from '@/lib/utils'

export function SearchField({ value, onChange, placeholder, label }: { value: string; onChange: (v: string) => void; placeholder: string; label: string }) {
  return (
    <div className="relative w-full">
      <label className="sr-only" htmlFor="search-field">{label}</label>
      <Search className="pointer-events-none absolute left-3 top-1/2 size-3.5 -translate-y-1/2 text-muted-foreground" aria-hidden />
      <input
        id="search-field"
        type="search"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
        autoComplete="off"
        className="h-9 w-full rounded-md border border-input bg-surface pl-9 pr-8 font-mono text-sm placeholder:font-sans placeholder:text-muted-foreground/70 focus:border-primary/50 focus:outline-none [&::-webkit-search-cancel-button]:hidden"
      />
      {value && (
        <button
          type="button"
          onClick={() => onChange('')}
          aria-label="Limpar pesquisa"
          className="absolute right-1.5 top-1/2 flex size-6 -translate-y-1/2 items-center justify-center rounded text-muted-foreground hover:text-foreground"
        >
          <X className="size-3.5" aria-hidden />
        </button>
      )}
    </div>
  )
}

export function SelectField<T extends string>({ label, value, onChange, options, className }: {
  label: string
  value: T
  onChange: (v: T) => void
  options: Array<{ value: T; label: string }>
  className?: string
}) {
  const active = value !== options[0]?.value
  return (
    <label className={cn('relative flex min-w-0 flex-col gap-1', className)}>
      <span className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground">{label}</span>
      <span className="relative">
        <select
          value={value}
          onChange={(e) => onChange(e.target.value as T)}
          className={cn(
            'h-9 w-full appearance-none truncate rounded-md border bg-surface pl-3 pr-8 text-sm focus:border-primary/50 focus:outline-none',
            active ? 'border-primary/40 text-foreground' : 'border-input text-muted-foreground',
          )}
        >
          {options.map((option) => (
            <option key={option.value} value={option.value} className="bg-card text-foreground">
              {option.label}
            </option>
          ))}
        </select>
        <ChevronDown className="pointer-events-none absolute right-2.5 top-1/2 size-3.5 -translate-y-1/2 text-muted-foreground" aria-hidden />
      </span>
    </label>
  )
}

export function Pagination({ page, pageCount, onChange, total, from, to }: { page: number; pageCount: number; onChange: (p: number) => void; total: number; from: number; to: number }) {
  return (
    <nav aria-label="Paginação" className="flex flex-col items-center justify-between gap-3 border-t border-border/70 px-4 py-3 text-xs text-muted-foreground sm:flex-row sm:px-5">
      <p className="tabular">
        {from.toLocaleString('pt-AO')}–{to.toLocaleString('pt-AO')} de {total.toLocaleString('pt-AO')}
      </p>
      <div className="flex items-center gap-2">
        <button
          type="button"
          onClick={() => onChange(page - 1)}
          disabled={page <= 1}
          className="h-8 rounded-md border border-border bg-card px-3 font-medium text-foreground transition-colors hover:border-primary/40 disabled:pointer-events-none disabled:opacity-40"
        >
          Anterior
        </button>
        <span className="px-1 tabular" aria-current="page">
          Página {page} de {pageCount}
        </span>
        <button
          type="button"
          onClick={() => onChange(page + 1)}
          disabled={page >= pageCount}
          className="h-8 rounded-md border border-border bg-card px-3 font-medium text-foreground transition-colors hover:border-primary/40 disabled:pointer-events-none disabled:opacity-40"
        >
          Seguinte
        </button>
      </div>
    </nav>
  )
}
