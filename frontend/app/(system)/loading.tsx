import ProspectLoader from "../../components/ProspectLoader";

export default function SystemLoading() {
  return (
    <ProspectLoader
      label="Carregando ambiente de trabalho"
      sublabel="Sincronizando Oráculo PNCP e Cofre da Laura"
    />
  );
}
