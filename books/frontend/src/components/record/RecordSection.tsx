import type { ReactNode } from "react"

export function RecordSection({ title, children }: {
    title?: string
    children: ReactNode
}) {
    return (
        <section className="min-w-0 space-y-5">
            {title && <h2 className="text-sm font-semibold tracking-tight">{title}</h2>}
            <dl className="space-y-5">{children}</dl>
        </section>
    )
}
