// 공통 이벤트 카테고리 정의
export const EVENT_CATEGORIES = [
    { id: '100m', label: '100m' },
    { id: '200m', label: '200m' },
    { id: '400m', label: '400m' },
    { id: '800m', label: '800m' },
    { id: '1600m', label: '1600m' },
    { id: '3200m', label: '3200m' },
    { id: '100x4 Relay', label: '100x4 Relay' },
    { id: '400x4 Relay', label: '400x4 Relay' },
]

// 카테고리 ID로 라벨 찾기
export function getCategoryLabel(categoryId) {
  const category = EVENT_CATEGORIES.find(cat => cat.id === categoryId)
  return category ? category.label : categoryId
}

// 카테고리 라벨로 ID 찾기
export function getCategoryId(categoryLabel) {
  const category = EVENT_CATEGORIES.find(cat => cat.label === categoryLabel)
  return category ? category.id : categoryLabel
}
