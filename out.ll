; ModuleID = "mylang"
target triple = "unknown-unknown-unknown"
target datalayout = ""

define void @"main"()
{
entry:
  %"addtmp" = add i32 2, 3
  %"a" = alloca i32
  store i32 %"addtmp", i32* %"a"
  ret void
}
