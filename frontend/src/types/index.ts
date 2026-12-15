export interface User {
  id: string;
  username: string;
  email: string;
  full_name: string;
  role: string;
  is_active: string;
}

export interface Asset {
  id: string;
  inventory_number: string;
  name: string;
  description: string;
  category_id: string;
  purchase_date: string;
  purchase_cost: number;
  current_value: number | null;
  condition: string;
  location: string;
  responsible_employee_id: string | null;
  department_id: string | null;
  status: string;
}

export interface Department {
  id: string;
  name: string;
  description: string;
  head_employee_id: string | null;
}

export interface Category {
  id: string;
  name: string;
  description: string;
  depreciation_rate: number;
}

export interface Employee {
  id: string;
  full_name: string;
  position: string;
  department_id: string;
  phone: string;
  email: string;
  employment_status: string;
}

export interface Movement {
  id: string;
  asset_id: string;
  from_location: string;
  to_location: string;
  from_department_id: string | null;
  to_department_id: string | null;
  responsible_employee_id: string | null;
  movement_date: string;
  reason: string;
}

export interface Disposal {
  id: string;
  asset_id: string;
  disposal_date: string;
  reason: string;
  responsible_employee_id: string | null;
  asset_value_at_disposal: number | null;
  notes: string;
}

export interface Statistics {
  total_assets: number;
  total_value: number;
  active_assets: number;
  in_repair_assets: number;
  written_off_assets: number;
  assets_by_category: Record<string, number>;
  assets_by_department: Record<string, number>;
  assets_by_condition: Record<string, number>;
  total_residual_value: number;
  depreciation_by_department: Record<string, { depreciated_amount: number; residual_value: number }>;
}

export interface AssetDepreciation {
  id: string;
  inventory_number: string;
  name: string;
  purchase_cost: number;
  purchase_date: string;
  annual_rate: number;
  years_in_use: number;
  depreciated_amount: number;
  residual_value: number;
  depreciation_percent: number;
  department_id: string | null;
}

export interface DescriptiveStats {
  count: number;
  mean: number;
  median: number;
  variance: number;
  std_dev: number;
  cv: number;
  min: number;
  max: number;
  skewness: number;
  excess_kurtosis: number;
  ci95_lower: number;
  ci95_upper: number;
}

export interface AnalyticsOverview {
  descriptive: DescriptiveStats;
  gini: number;
  hhi_by_department: number;
  pareto: {
    threshold_percent: number;
    assets_count: number;
    assets_percent: number;
    value_percent: number;
    top: { label: string; value: number; share_percent: number }[];
  };
  by_department_value: Record<string, number>;
  by_category_value: Record<string, number>;
  total_residual_value: number;
}

export interface TopsisResult {
  method: string;
  criteria: { key: string; label: string; direction: string; weight: number }[];
  ranking: {
    id: string;
    inventory_number: string;
    name: string;
    department: string;
    rank: number;
    score: number;
    distance_to_ideal: number;
    distance_to_anti_ideal: number;
    wear: number;
    residual_ratio: number;
  }[];
}

export interface ForecastResult {
  method: string;
  months: number;
  series: { month: number; residual_value: number }[];
  trend: { monthly_slope: number; intercept: number; r_squared: number; residual_std_dev: number };
  forecast: { month: number; residual_value: number; lower_95: number; upper_95: number };
  current_value: number;
}

export interface DepreciationMethod {
  key: string;
  label: string;
  formula: string;
  description: string;
}

export interface DepreciationSchedule {
  method: string;
  method_label: string;
  formula: string;
  annual_rate: number;
  factor: number;
  salvage_rate: number;
  salvage_value: number;
  useful_life: number;
  years_in_use: number;
  schedule: { year: number; opening_value: number; expense: number; closing_value: number }[];
  depreciated_amount: number;
  residual_value: number;
  depreciation_percent: number;
}
