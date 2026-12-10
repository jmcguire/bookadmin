import { useEffect, useState } from "react"
import { Link } from "react-router"
import { filesize } from "filesize"
import { ListingTable, type ListingColumn } from "@/components/listing/ListingTable"
import type { FileResponse, FilesResponse } from "../../responses"

const columns: ListingColumn<FileResponse>[] = [
    {
        id: "file", header: "File", width: "46%",
        cell: file => (
            <Link to={`/files/${encodeURIComponent(file.provider)}/${encodeURIComponent(file.file)}`}>
                {file.file}
            </Link>
        ),
    },
    { id: "provider", header: "Provider", width: "21%", cell: file => file.provider },
    { id: "size", header: "Size", width: "15%", align: "right", cell: file => <span className="tabular-nums">{filesize(file.size, { round: 0 })}</span> },
    {
        id: "status", header: "Status", width: "18%", align: "right",
        cell: file => <span className={file.imp ? "text-primary" : "text-muted-foreground"}>{file.imp ? "Imported" : "Not imported"}</span>,
    },
]

export function Files() {
    const [files, setFiles] = useState<FilesResponse>({ files: [] })
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState<string>()

    useEffect(() => {
        fetch("/books/api/import/files")
            .then(response => {
                if (!response.ok) throw new Error("Failed to load files")
                return response.json()
            })
            .then(data => setFiles(data))
            .catch(() => setError("Unable to load files. Please try again."))
            .finally(() => setLoading(false))
    }, [])

    return (
        <ListingTable
            title="Files"
            records={files.files}
            columns={columns}
            recordKey={file => `${file.provider}/${file.file}`}
            loading={loading}
            error={error}
        />
    )
}
