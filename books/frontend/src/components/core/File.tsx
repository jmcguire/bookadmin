import {useParams} from "react-router"
import { useEffect, useState } from "react";
import type {FileResponse} from '../../responses';
import {RecordLayout} from '@/components/record/RecordLayout'
import {RecordSection} from '@/components/record/RecordSection'
import {RecordField} from '@/components/record/RecordField'
import {RelatedRecords} from '@/components/record/RelatedRecords'
import type {RelatedRecord} from '@/components/record/RelatedRecords'
import { CheckCircle } from 'lucide-react'
import { filesize } from "filesize"
import { Button } from '@/components/ui/button'


export function File() {
    const {provider, filename} = useParams()
    const [file, setFile] = useState<FileResponse>();

    useEffect(() => {
        fetch(`/books/api/import/files/${provider}/${filename}`)
            .then((response) => response.json())
            .then((data) => setFile(data))
            .catch((error) => console.log(error));
    }, []);

	if (!file) {
		return <p>Loading...</p>;
	}

    let outputs
    let actions
    if (file.imp) {
        const imp: RelatedRecord = {
            id: file.imp.id,
            name: `import #${file.imp.id}`,
            type: "Import",
            href: `/imports/${encodeURIComponent(file.imp.id)}`,
        }
        outputs = <RelatedRecords title="Imports →" records={[imp]} />
    } else {
        actions =(<Button>Import File</Button>);
    }

    return (
        <RecordLayout
            type="File"
            name={file.file}
            subtitle={file.provider}
            actions={actions}
            outputs={outputs}
        >
            <RecordSection title="File details">
                <RecordField label="File Name">{file.file}</RecordField>
                <RecordField label="Provider">{file.provider}</RecordField>
                <RecordField label="Size">{filesize(file.size, { round: 0,  })}</RecordField>
                <RecordField label="Import status">{file.imp ? (<span className="inline-flex items-center gap-1.5 rounded-md bg-primary/10 px-2 py-0.5 text-xs font-medium text-primary"><CheckCircle aria-hidden="true" className="size-3.5" />Imported</span>) : (<span className="text-muted-foreground">Not imported</span>)}</RecordField>
            </RecordSection>
        </RecordLayout>
    )
}