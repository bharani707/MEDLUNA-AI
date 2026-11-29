import type { ComponentProps } from 'react';
import { cva, type VariantProps } from 'class-variance-authority';
import { cn } from '../../lib/utils';
const variants=cva('inline-flex items-center justify-center rounded-md px-4 py-2 text-sm font-medium disabled:opacity-50 disabled:pointer-events-none',{variants:{variant:{default:'bg-teal-700 text-white hover:bg-teal-800',outline:'border border-slate-400 bg-panel text-foreground'}},defaultVariants:{variant:'default'}});
export function Button({className,variant,type='button',...props}:ComponentProps<'button'>&VariantProps<typeof variants>){return <button type={type} className={cn(variants({variant}),className)} {...props}/>}
