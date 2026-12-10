import { Link } from "react-router"

export type RelatedRecord = {
    id: number
    name: string
    type: string
    href: string
}

export function RelatedRecords({ title, records }: {
    title: string
    records: RelatedRecord[]
}) {
    return (
        <section className="space-y-6">
            <h2 className="text-xs font-medium uppercase tracking-widest text-muted-foreground">{title}</h2>
            {records.length === 0 ? (
                <p className="text-sm text-muted-foreground">No related records.</p>
            ) : (
                <ul className="space-y-5">
                    {records.map(record => (
                        <li key={record.href} className="space-y-1">
                            <p className="text-xs text-muted-foreground">{record.type}</p>
                            <Link
                                to={record.href}
                                className="block break-words text-sm font-medium leading-relaxed text-primary underline-offset-4 hover:underline focus-visible:rounded-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                            >
                                {record.name}
                            </Link>
                            <p className="font-mono text-xs tabular-nums text-muted-foreground">#{record.id}</p>
                        </li>
                    ))}
                </ul>
            )}
        </section>
    )
}
