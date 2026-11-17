export const API_URL = "";
export type Product = {id:number;sku:string;name:string;category:string;description:string;price:number;currency:string;image_url:string|null;variants:Record<string,unknown>;active:boolean};
export async function getProducts():Promise<Product[]> { const r=await fetch("/api/products",{cache:"no-store"}); if(!r.ok) throw new Error("Unable to load products"); return r.json(); }
