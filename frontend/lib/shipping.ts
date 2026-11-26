export type ShippingTier = 'valley' | 'nearby_cities' | 'other_cities'

export interface ShippingMethod {
  id: ShippingTier
  label: string
  description: string
  price: number
}

export const SHIPPING_METHODS: ShippingMethod[] = [
  {
    id: 'valley',
    label: 'Home Delivery — Kathmandu, Lalitpur & Bhaktapur',
    description: 'Standard delivery within the valley',
    price: 99,
  },
  {
    id: 'nearby_cities',
    label: 'Home Delivery — Pokhara, Butwal & Narayanghat',
    description: 'Delivery to Pokhara, Butwal and Narayanghat',
    price: 170,
  },
  {
    id: 'other_cities',
    label: 'Home Delivery — Other Cities',
    description: 'Including Nepalgunj, Syangja, Itahari & Dharan',
    price: 200,
  },
]

export const DEFAULT_SHIPPING_TIER: ShippingTier = 'valley'

export function getShippingCost(tier: ShippingTier): number {
  return SHIPPING_METHODS.find((method) => method.id === tier)?.price ?? SHIPPING_METHODS[0].price
}

export function getShippingLabel(tier: ShippingTier): string {
  return SHIPPING_METHODS.find((method) => method.id === tier)?.label ?? ''
}
