/**
 * Complete list of all 28 Indian States and 8 Union Territories (36 total),
 * regional cuisine mappings, blood groups, religions/cultural options, and
 * expanded wellness focus goals for Swastha Assist onboarding.
 */

export const INDIA_STATES_AND_UTS: string[] = [
  // 28 States
  'Andhra Pradesh',
  'Arunachal Pradesh',
  'Assam',
  'Bihar',
  'Chhattisgarh',
  'Goa',
  'Gujarat',
  'Haryana',
  'Himachal Pradesh',
  'Jharkhand',
  'Karnataka',
  'Kerala',
  'Madhya Pradesh',
  'Maharashtra',
  'Manipur',
  'Meghalaya',
  'Mizoram',
  'Nagaland',
  'Odisha',
  'Punjab',
  'Rajasthan',
  'Sikkim',
  'Tamil Nadu',
  'Telangana',
  'Tripura',
  'Uttar Pradesh',
  'Uttarakhand',
  'West Bengal',
  // 8 Union Territories
  'Andaman and Nicobar Islands',
  'Chandigarh',
  'Dadra and Nagar Haveli and Daman and Diu',
  'Delhi (NCT)',
  'Jammu and Kashmir',
  'Ladakh',
  'Lakshadweep',
  'Puducherry',
];

export const REGIONAL_CUISINE_OPTIONS: string[] = [
  'Pan-India / Mixed',
  ...INDIA_STATES_AND_UTS.map((state) => `${state} Cuisine`),
];

export const BLOOD_GROUP_OPTIONS: string[] = [
  'A+',
  'A-',
  'B+',
  'B-',
  'AB+',
  'AB-',
  'O+',
  'O-',
  'Unknown / Not tested yet',
];

export const RELIGION_OPTIONS: string[] = [
  'Hinduism',
  'Islam',
  'Christianity',
  'Sikhism',
  'Buddhism',
  'Jainism',
  'Zoroastrianism (Parsi)',
  'Other',
  'Prefer not to say',
];

export const FOOD_BUDGET_TIERS = [
  { value: 'budget', label: 'Budget-conscious (under ₹3,500 / month)' },
  { value: 'moderate', label: 'Moderate (₹3,500 – ₹7,000 / month)' },
  { value: 'comfortable', label: 'Comfortable (₹7,000 – ₹12,000 / month)' },
  { value: 'flexible', label: 'Flexible (above ₹12,000 / month)' },
];

export interface WellnessGoalOption {
  label: string;
  adultOnly?: boolean;
}

export const WELLNESS_GOAL_OPTIONS: WellnessGoalOption[] = [
  { label: 'Improve daily routine' },
  { label: 'Improve sleep quality' },
  { label: 'Improve nutrition & home meals' },
  { label: 'Improve fitness & strength' },
  { label: 'Manage daily stress' },
  { label: 'Build consistent healthy habits' },
  { label: 'Maintain Digital Health Card records' },
  { label: 'General holistic wellness' },
  { label: 'Boost energy & stamina' },
  { label: 'Posture, flexibility & joint mobility' },
  { label: 'Budget-friendly Indian cooking' },
  { label: 'Immunity & seasonal rhythm (Dinacharya)' },
  { label: 'Digital well-being & screen balance' },
  { label: 'Mindfulness & emotional awareness' },
  { label: 'Healthy ageing & balance' },
  { label: 'Preventive check-ups & family care' },
  { label: "Women's wellness & menstrual health" },
  { label: 'Weight balance & metabolic awareness', adultOnly: true },
];
