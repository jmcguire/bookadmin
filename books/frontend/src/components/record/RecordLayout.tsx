import type { ReactNode } from "react"
import { Card, CardContent, CardHeader } from "@/components/ui/card"

type RecordLayoutProps = {
    type: string
    name: string
    id?: number
    subtitle?: ReactNode
    inputs?: ReactNode
    outputs?: ReactNode
    actions?: ReactNode
    children?: ReactNode
}

export function RecordLayout({
    type, name, id, subtitle, inputs, outputs, actions, children,
}: RecordLayoutProps) {
    return (
        <div className="mx-auto grid w-[1248px] shrink-0 grid-cols-[220px_760px_220px] items-start gap-6">
            <aside aria-label="Source records" className="min-w-0 pt-8">
                {inputs}
            </aside>

            <Card className="min-w-0 gap-0 rounded-none py-0 shadow-none ring-0">
                <CardHeader className="bg-primary/10 px-8 py-8">
                    <header className="min-w-0 space-y-3">
                        <p className="text-xs font-medium uppercase tracking-widest text-primary">{type}</p>
                        <h1 className="break-words text-3xl font-semibold leading-tight tracking-tight">{name}</h1>
                        {id != null && (
                            <p className="font-mono text-base tabular-nums text-muted-foreground">#{id}</p>
                        )}
                        {subtitle && <p className="text-sm text-muted-foreground">{subtitle}</p>}
                    </header>
                </CardHeader>
                <CardContent className="gap-9 p-8">
                    {children}
                    {actions && <div className="flex flex-wrap gap-2">{actions}</div>}
                </CardContent>
            </Card>

            <aside aria-label="Created records" className="min-w-0 pt-8">
                {outputs}
            </aside>
        </div>
    )
}
