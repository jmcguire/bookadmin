import {useParams} from "react-router"
import { useEffect, useState } from "react";
import type {ImportResponse} from '../../responses';
import {formattedDate} from '../../responses'
import {RecordLayout} from '@/components/record/RecordLayout'
import {RecordSection} from '@/components/record/RecordSection'
import {RecordField} from '@/components/record/RecordField'
import {RelatedRecords} from '@/components/record/RelatedRecords'
import type {RelatedRecord} from '@/components/record/RelatedRecords'
import { CheckCircle } from 'lucide-react'
import { filesize } from "filesize"
import { Button } from '@/components/ui/button'


export function Import() {
    const {id} = useParams()
    const [imp, setImp] = useState<ImportResponse>();

    useEffect(() => {
        fetch(`/books/api/import/import/${id}`)
            .then((response) => response.json())
            .then((data) => setImp(data))
            .catch((error) => console.log(error));
    }, []);

	if (!imp) {
		return <p>Loading...</p>;
	}

    const inputs = <RelatedRecords title="← Files" records={[]} />
    const outputs = <RelatedRecords title="Provenance →" records={[]} />

    const actions =(<Button>Process File</Button>);

    const isProcessed = false
    
    return (
        <RecordLayout
            type="Import"
            name={`Import #${imp.id}`}
            subtitle={imp.provider}
            actions={actions}
            inputs={inputs}
            outputs={outputs}
        >
            <RecordSection title="Import details">
                <RecordField label="File">{imp.filename}</RecordField>
                <RecordField label="Provider">{imp.provider}</RecordField>
                <RecordField label="Imported on">{formattedDate(imp)}</RecordField>
                <RecordField label="Import results">TBD</RecordField>
                <RecordField label="Process status">{isProcessed ? (<span className="inline-flex items-center gap-1.5 rounded-md bg-primary/10 px-2 py-0.5 text-xs font-medium text-primary"><CheckCircle aria-hidden="true" className="size-3.5" />Processed</span>) : (<span className="text-muted-foreground">Not processed</span>)}</RecordField>
            </RecordSection>
        </RecordLayout>
    )
}