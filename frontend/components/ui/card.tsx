import type { ComponentProps } from 'react';
import { cn } from '../../lib/utils';
export function Card({className,...props}:ComponentProps<'section'>){return <section className={cn('rounded-xl bg-panel p-6 shadow-sm',className)} {...props}/>}
export function CardTitle({className,...props}:ComponentProps<'h2'>){return <h2 className={cn('font-semibold',className)} {...props}/>}
export function CardContent({className,...props}:ComponentProps<'div'>){return <div className={cn('text-sm',className)} {...props}/>}
