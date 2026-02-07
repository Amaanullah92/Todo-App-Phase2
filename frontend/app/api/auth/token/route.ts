// app/api/auth/token/route.ts - Generate JWT from Better Auth session

import { auth } from "@/lib/auth";
import { NextRequest, NextResponse } from "next/server";
import jwt from "jsonwebtoken";

export async function GET(request: NextRequest) {
  try {
    // Get Better Auth session
    const session = await auth.api.getSession({
      headers: request.headers,
    });

    if (!session) {
      return NextResponse.json(
        { error: "Not authenticated" },
        { status: 401 }
      );
    }

    // Validate required environment variables
    const secret = process.env.BETTER_AUTH_SECRET;
    if (!secret || secret === "") {
      console.error("BETTER_AUTH_SECRET is not set");
      return NextResponse.json(
        { error: "Server configuration error" },
        { status: 500 }
      );
    }

    // Generate JWT token for backend
    const token = jwt.sign(
      {
        user_id: session.user.id,
        email: session.user.email,
        sub: session.user.id,
      },
      secret,
      {
        algorithm: "HS256",
        expiresIn: "7d",
      }
    );

    return NextResponse.json({ token });
  } catch (error) {
    console.error("Token generation error:", error);
    // Log more specific error information for debugging
    if (error instanceof Error) {
      console.error("Error details:", {
        name: error.name,
        message: error.message,
        stack: error.stack
      });
    }
    return NextResponse.json(
      { error: "Failed to generate token" },
      { status: 500 }
    );
  }
}
