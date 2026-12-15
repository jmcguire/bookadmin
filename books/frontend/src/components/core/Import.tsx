import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { RecordField } from "@/components/record/RecordField";
import { RecordFieldStats } from "@/components/record/RecordFieldStats";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import { Button } from "@/components/ui/button";
import { getFinalFilename } from "@/responses";
import type { ImportDetailResponse } from "../../responses";
import { formattedDate } from "../../responses";

export function Import() {
	const { id } = useParams();
	const [imp, setImp] = useState<ImportDetailResponse>();

	useEffect(() => {
		fetch(`/books/api/imports/${id}`)
			.then((response) => response.json())
			.then((data) => setImp(data))
			.catch((error) => console.log(error));
	}, [id]);

	if (!imp) {
		return <p>Loading...</p>;
	}

	const finalFilename = getFinalFilename(imp.filename);

	const inputs = (
		<RelatedRecords
			title="Source records"
			records={[
				{
					id: null,
					name: `${imp.provider}: ${finalFilename}`,
					type: "File",
					href: `/files/${encodeURIComponent(imp.provider)}/${encodeURIComponent(finalFilename)}`,
				},
			]}
		/>
	);
	const outputs = (
		<RelatedRecords
			title="Created records"
			viewAllHref={`/provenance?import_id=${imp.id}`}
			records={imp.provenance_records.map((provenance) => ({
				id: provenance.id,
				name: provenance.external_id,
				href: `/provenance/${provenance.id}`,
				type: "Provenance",
			}))}
		/>
	);

	const actions = (
		<>
			<Button>Process Records</Button>
			<Button variant="outline">Identify Records</Button>
		</>
	);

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
				<RecordField label="File">{finalFilename}</RecordField>
				<RecordField label="Provider">{imp.provider}</RecordField>
				<RecordField label="Imported on">{formattedDate(imp)}</RecordField>
				<RecordFieldStats label="Import results" stats={imp.results} />
				<RecordField label="Process status">{imp.is_processed}</RecordField>
				<RecordField label="Identity status">{imp.is_identified}</RecordField>
			</RecordSection>
		</RecordLayout>
	);
}
