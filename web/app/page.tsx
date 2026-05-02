import { promises as fs } from "fs";
import path from "path";
import InventoryClient from "./InventoryClient";

export default async function Home() {
  // Ler o arquivo JSON gerado pelo Python localmente
  const filePath = path.join(process.cwd(), "public", "data.json");
  let inventoryData = { items: [], total: 0 };
  
  try {
    const fileContents = await fs.readFile(filePath, "utf8");
    inventoryData = JSON.parse(fileContents);
  } catch (error) {
    console.error("Erro ao carregar o inventário:", error);
  }

  return (
    <main className="min-h-screen bg-slate-950">
      <InventoryClient 
        initialItems={inventoryData.items} 
        totalItems={inventoryData.total} 
      />
    </main>
  );
}
