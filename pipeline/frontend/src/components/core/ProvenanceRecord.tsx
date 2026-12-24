import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { RecordActions } from "@/components/record/RecordActions";
import { RecordField } from "@/components/record/RecordField";
import { RecordFieldCode } from "@/components/record/RecordFieldCode";
import { RecordFieldStatus } from "@/components/record/RecordFieldStatus";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import type { ProvenanceRecordDetailResponse } from "@/responses";
import { getFinalFilename } from "@/responses";

export function ProvenanceRecord() {
	const { id } = useParams();
	const [record, setRecord] = useState<ProvenanceRecordDetailResponse>();
	const [refresh, setRefresh] = useState(0);

	useEffect(() => {
		fetch(`/pipeline/api/provenance/${id}`)
			.then((response) => response.json())
			.then((data) => setRecord(data))
			.catch((error) => console.log(error));
	}, [id, refresh]);

	if (!record) {
		return <p>Loading...</p>;
	}

	const inputs = (
		<RelatedRecords
			title="Source records"
			records={[
				{
					id: record.import_id,
					name: `${record.import_provider}: ${getFinalFilename(record.import_filename)}`,
					type: "Import",
					href: `/imports/${encodeURIComponent(record.import_id)}`,
				},
			]}
		/>
	);

	const outputs = (
		<RelatedRecords
			title="Created records"
			viewAllHref={`/processed?provenance_record_id=${record.id}`}
			records={record.processed_records.map((processed) => ({
				id: processed.id,
				name: processed.record_title,
				href: `/processed/${processed.type}/${processed.id}`,
				type: `Processed ${processed.type}`,
			}))}
		/>
	);

	const actions = (
		<RecordActions
			actions={[
				{
					label: "Process Record",
					endpoint: `/pipeline/api/provenance/${id}:process`,
				},
			]}
			onSuccess={() => setRefresh((n) => n + 1)}
		/>
	);

	return (
		<RecordLayout
			type="Provenance Record"
			name={`Provenance #${record.id}`}
			subtitle={null}
			actions={actions}
			inputs={inputs}
			outputs={outputs}
		>
			<RecordSection title="Details">
				<RecordField label="ID">{record.id}</RecordField>
				<RecordField label="External ID">{record.external_id}</RecordField>
				<RecordField label="Revision">{record.revision}</RecordField>
				<RecordField label="Record Type">{record.record_type}</RecordField>
				<RecordFieldStatus
					label="Process status"
					yes="Processed"
					no="Not processed"
					check={!!record.is_processed}
				/>
			</RecordSection>
			<RecordSection title="Data">
				<RecordField label="Format">{record.data_format}</RecordField>
				<RecordFieldCode
					label="Unprocessed Data"
					value={record.unprocessed_data}
				/>
			</RecordSection>
		</RecordLayout>
	);
}
