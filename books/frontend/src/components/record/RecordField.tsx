import type { ReactNode } from "react"

export function RecordField({ label, children }: {
    label: string
    children: ReactNode
}) {
    return (
        <div className="grid grid-cols-[150px_minmax(0,1fr)] gap-6 text-sm">
            <dt className="font-medium text-muted-foreground">{label}</dt>
            <dd className="min-w-0 break-words leading-relaxed [&_a]:text-primary [&_a]:underline [&_a]:underline-offset-4 [&_pre]:max-w-full [&_pre]:overflow-x-auto">{children ?? <span className="text-muted-foreground">—</span>}</dd>
        </div>
    )
}
