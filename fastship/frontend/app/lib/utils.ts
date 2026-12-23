import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"
import { type Shipment, type ShipmentStatus } from "./client"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function getLatestStatus(shipment: Shipment) {
  const timeline = shipment.timeline ?? []
  return timeline[timeline.length - 1]?.status
}

export function getShipmentsCountForStatus(
  shipments: Shipment[],
  status: ShipmentStatus,
) {
  return shipments.filter((shipment) => getLatestStatus(shipment) === status).length
}
