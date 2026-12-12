import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { RecordField } from "@/components/record/RecordField";
import { RecordFieldStatus } from "@/components/record/RecordFieldStatus";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import { Button } from "@/components/ui/button";
import type { ImportResponse } from "../../responses";
import { formattedDate } from "../../responses";

export function Import() {
	const { id } = useParams();
	const [imp, setImp] = useState<ImportResponse>();

	useEffect(() => {
		fetch(`/books/api/imports/${id}`)
			.then((response) => response.json())
			.then((data) => setImp(data))
			.catch((error) => console.log(error));
	}, [id]);

	if (!imp) {
		return <p>Loading...</p>;
	}

	const inputs = <RelatedRecords title="← Files" records={[]} />;
	const outputs = <RelatedRecords title="Provenance →" records={[]} />;

	const actions = (
		<>
			<Button>Process Records</Button>
			<Button>Identify Records</Button>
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
				<RecordField label="File">{imp.filename}</RecordField>
				<RecordField label="Provider">{imp.provider}</RecordField>
				<RecordField label="Imported on">{formattedDate(imp)}</RecordField>
				<RecordField label="Import results">TBD</RecordField>
				<RecordFieldStatus
					label="Process status"
					yes="All processed"
					no="Not all processed"
					check={!!imp.is_processed}
				/>
				<RecordFieldStatus
					label="Identify status"
					yes="All identified"
					no="Not all identified"
					check={!!imp.is_identified}
				/>
			</RecordSection>
		</RecordLayout>
	);
}
